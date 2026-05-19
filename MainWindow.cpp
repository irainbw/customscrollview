#include "MainWindow.h"
#include "CategoriesScrollView.h"
#include "CommunityVoiceDelegate.h"
#include "VoiceFeedTypes.h"
#include "CommunityVoiceModel.h"

#include <QAbstractItemModel>
#include <QAbstractItemView>
#include <QButtonGroup>
#include <QComboBox>
#include <QFrame>
#include <QHBoxLayout>
#include <QLabel>
#include <QLineEdit>
#include <QListView>
#include <QPushButton>
#include <QScrollArea>
#include <QSignalBlocker>
#include <QStackedWidget>
#include <QTimer>
#include <QVBoxLayout>
#include <QEvent>
#include <QVector>
#include <memory>

namespace {
constexpr int kOuterMargin = 8;
constexpr int kSidebarWidth = 72;
constexpr int kColumnGap = 8;
constexpr int kTitleHeight = 48;
constexpr int kRightPanelWidth = 284;
constexpr int kCenterInnerPad = 24;
constexpr int kHeroRowHeight = 140;
constexpr int kNavbarHeight = 56;
constexpr int kHeaderCellHeight = 68;
constexpr int kBottomAudioHeight = 156;

QFrame* makeCard(const QString& text, int minW, int minH)
{
    auto* f = new QFrame;
    f->setMinimumSize(minW, minH);
    f->setFrameShape(QFrame::StyledPanel);
    auto* lay = new QVBoxLayout(f);
    auto* lb = new QLabel(text);
    lb->setAlignment(Qt::AlignCenter);
    lb->setStyleSheet(QStringLiteral("color:#aaa;font-size:12px;"));
    lay->addWidget(lb);
    f->setStyleSheet(QStringLiteral("QFrame{background:#2a2a30;border:1px solid #3d3d45;border-radius:6px;}"));
    return f;
}

QWidget* buildBannerRow(QWidget* parent)
{
    auto* w = new QWidget(parent);
    w->setFixedHeight(kHeroRowHeight);
    auto* lay = new QHBoxLayout(w);
    lay->setContentsMargins(0, 0, kCenterInnerPad, 0);
    lay->setSpacing(63);
    lay->addWidget(makeCard(QStringLiteral("Hero L"), 260, kHeroRowHeight), 0);
    lay->addWidget(makeCard(QStringLiteral("GORILLAZ / CTA"), 340, kHeroRowHeight), 0);
    lay->addWidget(makeCard(QStringLiteral("Hero R"), 260, kHeroRowHeight), 0);
    lay->addStretch(1);
    return w;
}

QWidget* buildHeaderCellRow(QWidget* parent)
{
    auto* w = new QWidget(parent);
    w->setFixedHeight(kHeaderCellHeight);
    auto* lay = new QHBoxLayout(w);
    lay->setContentsMargins(0, 0, kCenterInnerPad, 0);
    auto* header = new QLabel(QStringLiteral("Header Cell"));
    header->setAlignment(Qt::AlignVCenter | Qt::AlignLeft);
    header->setStyleSheet(QStringLiteral("color:#888;"));
    lay->addWidget(header);
    lay->addStretch(1);
    return w;
}

QPushButton* makeTopTab(const QString& text, bool checked)
{
    auto* b = new QPushButton(text);
    b->setCheckable(true);
    b->setChecked(checked);
    b->setCursor(Qt::PointingHandCursor);
    b->setStyleSheet(QStringLiteral(
        "QPushButton{background:transparent;border:none;color:#b4b4b4;padding:0 4px 8px 4px;font-size:14px;}"
        "QPushButton:checked{color:#685cff;border-bottom:2px solid #685cff;font-weight:600;}"));
    return b;
}

QVector<QVector<VoiceItem>> makeDemoFeaturedSections()
{
    const int n = 6;
    QVector<QVector<VoiceItem>> out;
    out.reserve(n);
    for (int i = 0; i < n; ++i) {
        QVector<VoiceItem> voices;
        voices.reserve(6);
        for (int j = 0; j < 6; ++j) {
            VoiceItem v;
            v.kind = i;
            v.author = QStringLiteral("作者 %1").arg(j + 1);
            v.audioName = QStringLiteral("语音 %1").arg(i * 10 + j);
            voices.push_back(std::move(v));
        }
        out.push_back(std::move(voices));
    }
    return out;
}

int nextVoiceTestSeq()
{
    static int s = 1000;
    return ++s;
}

VoiceItem makeTestVoice(int kind)
{
    VoiceItem v;
    const int n = nextVoiceTestSeq();
    v.kind = kind;
    v.author = QStringLiteral("测 %1").arg(n);
    v.audioName = QStringLiteral("条 %1").arg(n);
    return v;
}

/// IconMode 网格在宽度变化时需重算行数，使列表本身不出现竖向滚动条，整页由外层 QScrollArea 滚动（顶部与网格一体）。
static void adjustCommunityGridListHeight(QListView* list, const QAbstractItemModel* model)
{
    if (!list || !model)
        return;
    const int n = model->rowCount(QModelIndex());
    const QSize gs = list->gridSize();
    const int sp = qMax(0, list->spacing());
    int w = list->viewport()->width();
    if (w <= 0)
        w = qMax(1, list->width());
    const int cellStrideX = gs.width() + sp;
    const int perRow = qMax(1, (w + sp) / cellStrideX);
    const int rows = n <= 0 ? 1 : (n + perRow - 1) / perRow;
    const int h = rows * gs.height() + qMax(0, rows - 1) * sp;
    list->setFixedHeight(qMax(gs.height(), h));
}

struct CommunityInnerResizeFilter final : QObject {
    QListView* list = nullptr;
    const QAbstractItemModel* model = nullptr;
    CommunityInnerResizeFilter(QWidget* watched, QListView* l, const QAbstractItemModel* m)
        : QObject(watched)
        , list(l)
        , model(m)
    {
        watched->installEventFilter(this);
    }
    bool eventFilter(QObject* watched, QEvent* event) override
    {
        Q_UNUSED(watched);
        if (event->type() == QEvent::Resize && list && model)
            adjustCommunityGridListHeight(list, model);
        return false;
    }
};

/// Featured / Community 两页各有一套 Tab；槽在 buildCenterColumn 返回后仍会触发，
/// 禁止在 std::function 里用引用捕获栈上的 QPushButton*（返回后悬空导致切换 stack 崩溃）。
struct CenterTabSyncState final {
    QStackedWidget* stack = nullptr;
    QPushButton* f0 = nullptr;
    QPushButton* c0 = nullptr;
    QPushButton* f1 = nullptr;
    QPushButton* c1 = nullptr;

    void apply(int id) const
    {
        if (!stack)
            return;
        const int t = qBound(0, id, 1);
        stack->setCurrentIndex(t);
        if (f0) {
            const QSignalBlocker b(f0);
            f0->setChecked(t == 0);
        }
        if (c0) {
            const QSignalBlocker b(c0);
            c0->setChecked(t == 1);
        }
        if (f1) {
            const QSignalBlocker b(f1);
            f1->setChecked(t == 0);
        }
        if (c1) {
            const QSignalBlocker b(c1);
            c1->setChecked(t == 1);
        }
    }
};

} // namespace

MainWindow::MainWindow(QWidget* parent)
    : QMainWindow(parent)
{
    setWindowTitle(QStringLiteral("VoiceWave"));
    auto* central = new QWidget;
    setCentralWidget(central);

    auto* outer = new QHBoxLayout(central);
    outer->setContentsMargins(kOuterMargin, kOuterMargin, kOuterMargin, kOuterMargin);
    outer->setSpacing(kColumnGap);

    outer->addWidget(buildSidebar());

    auto* mainColumn = new QWidget;
    auto* mainLay = new QVBoxLayout(mainColumn);
    mainLay->setContentsMargins(0, 0, 0, 0);
    mainLay->setSpacing(kColumnGap);

    QWidget* titleBar = buildTitleBar();
    mainLay->addWidget(titleBar);
    mainLay->setStretchFactor(titleBar, 0);

    auto* body = new QWidget;
    auto* bodyLay = new QHBoxLayout(body);
    bodyLay->setContentsMargins(0, 0, 0, 0);
    bodyLay->setSpacing(kColumnGap);
    bodyLay->addWidget(buildCenterColumn(), 1);
    bodyLay->addWidget(buildRightPanel());

    mainLay->addWidget(body, 1);

    outer->addWidget(mainColumn, 1);

    setStyleSheet(QStringLiteral(
        "QMainWindow{background:#121214;}"
        "QLabel{color:#e8e8ec;}"
        "QLineEdit{background:#2a2a30;border:1px solid #3d3d45;border-radius:6px;padding:6px 10px;color:#e8e8ec;}"
        "QPushButton{background:#3d3d45;color:#e8e8ec;border:none;border-radius:6px;padding:6px 12px;}"
        "QPushButton:hover{background:#4a4a52;}"));
}

QWidget* MainWindow::buildSidebar()
{
    auto* w = new QWidget;
    w->setFixedWidth(kSidebarWidth);
    auto* lay = new QVBoxLayout(w);
    lay->setContentsMargins(8, 16, 8, 16);
    lay->setSpacing(12);
    for (int i = 0; i < 5; ++i) {
        auto* b = new QPushButton(QString::number(i + 1));
        b->setFixedSize(40, 40);
        lay->addWidget(b, 0, Qt::AlignHCenter);
    }
    lay->addStretch(1);
    w->setStyleSheet(QStringLiteral("QWidget#sidebar{background:#1a1a1e;}"));
    w->setObjectName(QStringLiteral("sidebar"));
    return w;
}

QWidget* MainWindow::buildTitleBar()
{
    auto* bar = new QWidget;
    bar->setFixedHeight(kTitleHeight);
    auto* lay = new QHBoxLayout(bar);
    lay->setContentsMargins(kCenterInnerPad, 8, kCenterInnerPad, 8);

    auto* brand = new QLabel(QStringLiteral("VoiceWave"));
    QFont f = brand->font();
    f.setPointSize(12);
    f.setBold(true);
    brand->setFont(f);
    lay->addWidget(brand);

    lay->addSpacing(36);

    auto* search = new QLineEdit;
    search->setPlaceholderText(QStringLiteral("Search"));
    search->setFixedHeight(32);
    search->setFixedWidth(360);
    lay->addWidget(search);

    lay->addStretch(1);

    const QStringList btnLabels = {QStringLiteral("Upgrade"),
        QStringLiteral("User"), QStringLiteral("Feed"),
        QStringLiteral("|"), QStringLiteral("⋯"),
        QStringLiteral("─"), QStringLiteral("□"), QStringLiteral("×")};
    for (const QString& t : btnLabels) {
        auto* b = new QPushButton(t);
        if (t == QStringLiteral("|")) {
            b->setEnabled(false);
            b->setFixedWidth(8);
        } else
            b->setFixedSize(30, 30);
        lay->addWidget(b);
        if (t != QStringLiteral("|"))
            lay->addSpacing(14);
    }

    return bar;
}

QWidget* MainWindow::buildCenterColumn()
{
    auto* col = new QWidget;
    auto* v = new QVBoxLayout(col);
    v->setContentsMargins(kCenterInnerPad, 0, 0, 0);
    v->setSpacing(0);

    auto* stack = new QStackedWidget(col);
    auto tabSync = std::make_shared<CenterTabSyncState>();
    tabSync->stack = stack;

    auto* featuredPage = new QWidget(stack);
    auto* fv = new QVBoxLayout(featuredPage);
    fv->setContentsMargins(0, 0, 0, 0);
    fv->setSpacing(0);

    auto* categories = new CategoriesScrollView(featuredPage);
    auto* header0 = new QWidget(featuredPage);
    auto* hv0 = new QVBoxLayout(header0);
    hv0->setContentsMargins(0, 0, 0, 0);
    hv0->setSpacing(0);
    hv0->addWidget(buildBannerRow(header0));

    {
        auto* tabRow = new QWidget(header0);
        tabRow->setFixedHeight(kNavbarHeight);
        auto* hlay = new QHBoxLayout(tabRow);
        hlay->setContentsMargins(0, 0, kCenterInnerPad, 0);
        hlay->setSpacing(24);
        tabSync->f0 = makeTopTab(QStringLiteral("Featured"), true);
        tabSync->c0 = makeTopTab(QStringLiteral("Community"), false);
        auto* g0 = new QButtonGroup(tabRow);
        g0->setExclusive(true);
        g0->addButton(tabSync->f0, 0);
        g0->addButton(tabSync->c0, 1);
        hlay->addWidget(tabSync->f0, 0, Qt::AlignBottom);
        hlay->addWidget(tabSync->c0, 0, Qt::AlignBottom);
        hlay->addStretch(1);
        QObject::connect(g0, QOverload<int>::of(&QButtonGroup::buttonClicked), tabRow,
            [tabSync](int x) { tabSync->apply(x); });
        hv0->addWidget(tabRow);
    }
    hv0->addWidget(buildHeaderCellRow(header0));
    header0->adjustSize();
    categories->setHeaderWidget(header0);
    categories->setVoices(QVector<QVector<VoiceItem>>{});
    {
        auto* testBar = new QWidget(featuredPage);
        auto* th = new QHBoxLayout(testBar);
        th->setContentsMargins(0, 8, kCenterInnerPad, 8);
        th->setSpacing(8);

        auto makeBtn = [&](const QString& text) {
            auto* b = new QPushButton(text, testBar);
            b->setCursor(Qt::PointingHandCursor);
            b->setStyleSheet(QStringLiteral(
                "QPushButton{background:#2a2a30;color:#e8e8ec;border:1px solid #3d3d45;border-radius:6px;padding:6px 10px;font-size:12px;}"));
            return b;
        };

        auto* bAppendVoice = makeBtn(QStringLiteral("appendVoice"));
        QObject::connect(bAppendVoice, &QPushButton::clicked, testBar, [categories] {
            categories->appendVoice(makeTestVoice(0));
        });
        th->addWidget(bAppendVoice);

        auto* bAppendVoices = makeBtn(QStringLiteral("appendVoices"));
        QObject::connect(bAppendVoices, &QPushButton::clicked, testBar, [categories] {
            QVector<VoiceItem> batch;
            batch.append(makeTestVoice(0));
            batch.append(makeTestVoice(0));
            batch.append(makeTestVoice(1));
            categories->appendVoices(batch);
        });
        th->addWidget(bAppendVoices);

        auto* bSetOne = makeBtn(QStringLiteral("setVoices 单分区"));
        QObject::connect(bSetOne, &QPushButton::clicked, testBar, [categories] {
            QVector<VoiceItem> one;
            one.append(makeTestVoice(2));
            one.append(makeTestVoice(2));
            one.append(makeTestVoice(2));
            categories->setVoices(one);
        });
        th->addWidget(bSetOne);

        auto* bSetChunks = makeBtn(QStringLiteral("setVoices 分段"));
        QObject::connect(bSetChunks, &QPushButton::clicked, testBar, [categories] {
            QVector<QVector<VoiceItem>> chunks;
            QVector<VoiceItem> a;
            a.append(makeTestVoice(10));
            a.append(makeTestVoice(10));
            chunks.append(std::move(a));
            QVector<VoiceItem> b;
            b.append(makeTestVoice(11));
            chunks.append(std::move(b));
            categories->setVoices(chunks);
        });
        th->addWidget(bSetChunks);

        auto* bReset = makeBtn(QStringLiteral("重置 Demo"));
        QObject::connect(bReset, &QPushButton::clicked, testBar, [categories] {
            categories->setVoices(makeDemoFeaturedSections());
        });
        th->addWidget(bReset);

        th->addStretch(1);
        fv->addWidget(testBar, 0);
    }
    fv->addWidget(categories, 1);

    auto* commScroll = new QScrollArea(stack);
    commScroll->setFrameShape(QFrame::NoFrame);
    commScroll->setWidgetResizable(true);
    commScroll->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    commScroll->viewport()->setStyleSheet(QStringLiteral("background:#121214;"));
    commScroll->setStyleSheet(QStringLiteral(
        "QScrollArea{border:none;background:#121214;}"
        "QScrollBar:vertical{background:transparent;width:8px;margin:0;}"
        "QScrollBar::handle:vertical{background:#2a2a30;border-radius:4px;min-height:36px;}"
        "QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}"));

    auto* commInner = new QWidget;
    commInner->setStyleSheet(QStringLiteral("background:#121214;"));
    auto* cvl = new QVBoxLayout(commInner);
    cvl->setContentsMargins(0, 0, 0, 0);
    cvl->setSpacing(0);

    auto* header1 = new QWidget(commInner);
    auto* hv1 = new QVBoxLayout(header1);
    hv1->setContentsMargins(0, 0, 0, 0);
    hv1->setSpacing(0);
    hv1->addWidget(buildBannerRow(header1));
    {
        auto* tabRow = new QWidget(header1);
        tabRow->setFixedHeight(kNavbarHeight);
        auto* hlay = new QHBoxLayout(tabRow);
        hlay->setContentsMargins(0, 0, kCenterInnerPad, 0);
        hlay->setSpacing(24);
        tabSync->f1 = makeTopTab(QStringLiteral("Featured"), true);
        tabSync->c1 = makeTopTab(QStringLiteral("Community"), false);
        auto* g1 = new QButtonGroup(tabRow);
        g1->setExclusive(true);
        g1->addButton(tabSync->f1, 0);
        g1->addButton(tabSync->c1, 1);
        hlay->addWidget(tabSync->f1, 0, Qt::AlignBottom);
        hlay->addWidget(tabSync->c1, 0, Qt::AlignBottom);
        hlay->addStretch(1);
        QObject::connect(g1, QOverload<int>::of(&QButtonGroup::buttonClicked), tabRow,
            [tabSync](int x) { tabSync->apply(x); });
        hv1->addWidget(tabRow);
    }
    hv1->addWidget(buildHeaderCellRow(header1));
    header1->adjustSize();
    cvl->addWidget(header1);

    auto* list = new QListView(commInner);
    auto* model = new CommunityVoiceModel(list);
    auto* del = new CommunityVoiceDelegate(list);
    list->setModel(model);
    list->setItemDelegate(del);
    list->setViewMode(QListView::IconMode);
    list->setUniformItemSizes(true);
    list->setIconSize(QSize(CommunityVoiceDelegate::kCardW, CommunityVoiceDelegate::kCardH));
    list->setGridSize(QSize(146, 212));
    list->setSpacing(36);
    list->setWordWrap(true);
    list->setResizeMode(QListView::Adjust);
    list->setWrapping(true);
    list->setMovement(QListView::Static);
    list->setFlow(QListView::LeftToRight);
    list->setVerticalScrollMode(QAbstractItemView::ScrollPerPixel);
    list->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    list->setVerticalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    list->setSelectionMode(QAbstractItemView::SingleSelection);
    list->setFrameShape(QFrame::NoFrame);
    list->setStyleSheet(
        QStringLiteral("QListView{background:transparent;outline:none;border:none;}"));
    cvl->addWidget(list, 0);

    commScroll->setWidget(commInner);
    new CommunityInnerResizeFilter(commInner, list, model);

    const auto bumpCommunityList = [list, model]() { adjustCommunityGridListHeight(list, model); };
    QObject::connect(model, &QAbstractItemModel::modelReset, list, bumpCommunityList);
    QObject::connect(model, &QAbstractItemModel::rowsInserted, list, bumpCommunityList);
    QObject::connect(model, &QAbstractItemModel::rowsRemoved, list, bumpCommunityList);
    QObject::connect(stack, &QStackedWidget::currentChanged, list,
        [list, model](int index) {
            if (index == 1)
                adjustCommunityGridListHeight(list, model);
        });
    QTimer::singleShot(0, list, bumpCommunityList);

    stack->addWidget(featuredPage);
    stack->addWidget(commScroll);
    v->addWidget(stack, 1);

    auto* bottom = new QFrame;
    bottom->setFixedHeight(kBottomAudioHeight);
    bottom->setFrameShape(QFrame::StyledPanel);
    bottom->setStyleSheet(QStringLiteral("QFrame{background:#1e1e22;border-top:1px solid #3d3d45;}"));
    auto* bl = new QVBoxLayout(bottom);
    auto* audio = new QLabel(QStringLiteral("音控条 (460×140 居中区，稿面底部)"));
    audio->setAlignment(Qt::AlignCenter);
    audio->setStyleSheet(QStringLiteral("color:#888;"));
    bl->addWidget(audio);
    v->addWidget(bottom);

    return col;
}

QWidget* MainWindow::buildRightPanel()
{
    auto* panel = new QWidget;
    panel->setFixedWidth(kRightPanelWidth);
    auto* v = new QVBoxLayout(panel);
    v->setContentsMargins(16, 69, 16, 16);
    v->setSpacing(16);

    auto* avatarRow = new QHBoxLayout;
    auto* circle = makeCard(QStringLiteral("AI\navatar"), 100, 100);
    avatarRow->addStretch(1);
    avatarRow->addWidget(circle);
    avatarRow->addStretch(1);
    v->addLayout(avatarRow);

    auto* name = new QLineEdit(QStringLiteral("Edit name"));
    v->addWidget(name);
    auto* by = new QLabel(QStringLiteral("By Fülöp Kata"));
    by->setAlignment(Qt::AlignHCenter);
    by->setStyleSheet(QStringLiteral("color:#888;font-size:11px;"));
    v->addWidget(by);

    auto* desc = new QLabel(
        QStringLiteral("Yo Reddit! What’s a small thing that anyone can do at nearly anytime to improve "
                       "their mood and make…"));
    desc->setWordWrap(true);
    desc->setStyleSheet(QStringLiteral("color:#bbb;font-size:11px;"));
    v->addWidget(desc);

    auto* stats = new QHBoxLayout;
    stats->addWidget(new QLabel(QStringLiteral("♥ 1314")));
    stats->addWidget(new QLabel(QStringLiteral("👍 520")));
    stats->addWidget(new QLabel(QStringLiteral("👎")));
    stats->addStretch(1);
    v->addLayout(stats);

    v->addWidget(new QPushButton(QStringLiteral("Button / keybind")));

    auto* sliders = new QVBoxLayout;
    sliders->addWidget(new QLabel(QStringLiteral("Preset rows")));
    sliders->addWidget(new QPushButton(QStringLiteral("Row A")));
    sliders->addWidget(new QPushButton(QStringLiteral("Row B")));
    sliders->addWidget(new QPushButton(QStringLiteral("Row C")));
    v->addLayout(sliders);

    auto* dd = new QComboBox;
    dd->addItem(QStringLiteral("Dropdown"));
    v->addWidget(dd);
    v->addWidget(new QLabel(QStringLiteral("Slider")));
    v->addStretch(1);
    return panel;
}
