#include "CategoriesScrollView.h"
#include "HorizontalVoiceDelegate.h"
#include "HorizontalVoiceListModel.h"

#include <QAbstractItemView>
#include <QFrame>
#include <QHBoxLayout>
#include <QLabel>
#include <QListView>
#include <QResizeEvent>
#include <QScrollBar>
#include <QTimer>
#include <QSizePolicy>
#include <QEvent>

#include <functional>
#include <QVBoxLayout>

CategoriesScrollView::CategoriesScrollView(QWidget* parent)
    : QAbstractScrollArea(parent)
{
    setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    setVerticalScrollBarPolicy(Qt::ScrollBarAsNeeded);
    setFrameShape(QFrame::NoFrame);
    viewport()->setStyleSheet(QStringLiteral("background:#121214;"));
    setStyleSheet(QStringLiteral(
        "QAbstractScrollArea{border:none;background:#121214;}"
        "QScrollBar:vertical{background:transparent;width:8px;margin:0;}"
        "QScrollBar::handle:vertical{background:#2a2a30;border-radius:4px;min-height:36px;}"
        "QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0;}"));

    notifySectionCountChanged();
}

void CategoriesScrollView::setHeaderWidget(QWidget* header)
{
    if (m_header == header)
        return;
    if (m_header)
        m_header->deleteLater();
    m_header = header;
    if (m_header) {
        m_header->setParent(viewport());
        m_header->show();
        m_headerH = m_header->sizeHint().height();
    } else {
        m_headerH = 0;
    }
    notifySectionCountChanged();
}

void CategoriesScrollView::appendVoice(const VoiceItem& item)
{
    const int kind = item.kind;
    if (!m_voicesByKind.contains(kind)) {
        QVector<VoiceItem> vec;
        vec.append(item);
        m_voicesByKind.insert(kind, std::move(vec));
        m_kindOrder.append(kind);
        notifySectionCountChanged();
        return;
    }
    const int row = rowIndexForKind(kind);
    if (HorizontalVoiceListModel* m = m_activeSectionModels.value(row, nullptr))
        m->appendItem(item);
    else
        m_voicesByKind[kind].push_back(item);
}

void CategoriesScrollView::appendVoices(const QVector<VoiceItem>& voices)
{
    for (const VoiceItem& v : voices)
        appendVoice(v);
}

void CategoriesScrollView::setVoices(const QVector<QVector<VoiceItem>>& chunks)
{
    const QList<int> keys = m_activeSections.keys();
    for (int k : keys) {
        m_activeSectionModels.remove(k);
        if (auto* w = m_activeSections.take(k))
            w->deleteLater();
    }
    m_voicesByKind.clear();
    m_kindOrder.clear();
    for (const QVector<VoiceItem>& chunk : chunks) {
        if (chunk.isEmpty())
            continue;
        const int kind = chunk.first().kind;
        if (!m_voicesByKind.contains(kind)) {
            m_kindOrder.append(kind);
            m_voicesByKind.insert(kind, chunk);
            continue;
        }
        m_voicesByKind[kind].append(chunk);
    }
    verticalScrollBar()->setValue(0);
    notifySectionCountChanged();
}

void CategoriesScrollView::setVoices(const QVector<VoiceItem>& voices)
{
    if (voices.isEmpty())
        return;
    const int kind = voices.first().kind;
    if (m_voicesByKind.contains(kind)) {
        const int row = rowIndexForKind(kind);
        const bool hadVisual = row >= 0 && m_activeSections.contains(row);
        m_voicesByKind[kind] = voices;
        if (hadVisual)
            invalidateSectionVisual(row);
    } else {
        m_voicesByKind.insert(kind, voices);
        m_kindOrder.append(kind);
    }
    notifySectionCountChanged();
}

void CategoriesScrollView::invalidateSectionVisual(int index)
{
    m_activeSectionModels.remove(index);
    if (auto* w = m_activeSections.take(index))
        w->deleteLater();
}

void CategoriesScrollView::notifySectionCountChanged()
{
    updateScrollBarRange();
    auto* sb = verticalScrollBar();
    sb->setValue(qMin(sb->value(), sb->maximum()));
    updateVisibleSections();
}

void CategoriesScrollView::resizeEvent(QResizeEvent* event)
{
    QAbstractScrollArea::resizeEvent(event);
    if (m_header)
        m_header->setFixedWidth(viewport()->width());
    notifySectionCountChanged();
}

void CategoriesScrollView::scrollContentsBy(int dx, int dy)
{
    Q_UNUSED(dx)
    Q_UNUSED(dy)
    updateVisibleSections();
}

int CategoriesScrollView::rowIndexForKind(int kind) const
{
    for (int i = 0; i < m_kindOrder.size(); ++i) {
        if (m_kindOrder.at(i) == kind)
            return i;
    }
    return -1;
}

QVector<VoiceItem>* CategoriesScrollView::mutableVoicesAtRow(int row)
{
    if (row < 0 || row >= m_kindOrder.size())
        return nullptr;
    const int kind = m_kindOrder.at(row);
    auto it = m_voicesByKind.find(kind);
    if (it == m_voicesByKind.end())
        return nullptr;
    return &it.value();
}

QString CategoriesScrollView::effectiveSectionTitle(int row) const
{
    if (row < 0 || row >= m_kindOrder.size())
        return {};
    return displayTitleForKind(m_kindOrder.at(row));
}

qint64 CategoriesScrollView::contentHeight() const
{
    return static_cast<qint64>(m_headerH)
        + static_cast<qint64>(m_kindOrder.size()) * static_cast<qint64>(kSectionHeight);
}

void CategoriesScrollView::updateScrollBarRange()
{
    const qint64 total = contentHeight();
    const int vpH = qMax(1, viewport()->height());
    const qint64 maxScroll = qMax<qint64>(0, total - vpH);
    if (maxScroll > kInt32Max) {
        m_scrollScale = static_cast<double>(maxScroll) / static_cast<double>(kInt32Max);
        verticalScrollBar()->setRange(0, kInt32Max);
        verticalScrollBar()->setPageStep(qMax(1, static_cast<int>(vpH / m_scrollScale)));
        verticalScrollBar()->setSingleStep(qMax(1, static_cast<int>(24 / m_scrollScale)));
    } else {
        m_scrollScale = 1.0;
        verticalScrollBar()->setRange(0, static_cast<int>(maxScroll));
        verticalScrollBar()->setPageStep(vpH);
        verticalScrollBar()->setSingleStep(24);
    }
}

void CategoriesScrollView::materializeSection(int idx)
{
    QVector<VoiceItem>* voices = mutableVoicesAtRow(idx);
    if (!voices)
        return;

    auto* section = new QWidget(viewport());
    auto* v = new QVBoxLayout(section);
    v->setContentsMargins(0, 0, 24, 0);
    v->setSpacing(8);

    auto* title = new QLabel(effectiveSectionTitle(idx));
    title->setStyleSheet(QStringLiteral("color:#e8e8ec;font-size:24px;font-weight:700;"));
    // 将 "more" 放到 title 同一行显示（右侧）。
    auto* titleRow = new QWidget(section);
    auto* titleLay = new QHBoxLayout(titleRow);
    titleLay->setContentsMargins(0, 0, 0, 0);
    titleLay->setSpacing(0);
    titleLay->addWidget(title, 1);

    // 横向列表不使用横向滚动条；溢出时显示 "more" 文案（在 title 行的右侧）。
    auto* listWrap = new QWidget(section);
    auto* hlay = new QHBoxLayout(listWrap);
    hlay->setContentsMargins(0, 0, 0, 0);
    hlay->setSpacing(0);

    auto* list = new QListView(listWrap);
    auto* model = new HorizontalVoiceListModel(list);
    model->bind(voices);

    auto* delegate = new HorizontalVoiceDelegate(list);
    list->setItemDelegate(delegate);
    list->setModel(model);
    list->setFlow(QListView::LeftToRight);
    list->setWrapping(false);
    list->setHorizontalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    list->setVerticalScrollBarPolicy(Qt::ScrollBarAlwaysOff);
    list->setFixedHeight(HorizontalVoiceDelegate::kCellH);
    list->setSelectionMode(QAbstractItemView::SingleSelection);
    list->setUniformItemSizes(true);
    list->setMouseTracking(true);
    list->setSpacing(36);
    list->setVerticalScrollMode(QAbstractItemView::ScrollPerPixel);
    list->setFrameShape(QFrame::NoFrame);
    list->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Fixed);
    list->setStyleSheet(QStringLiteral(
        "QListView{background:transparent;outline:none;border:none;}"
        "QScrollBar:horizontal{background:transparent;height:0px;margin:0;}"));

    auto* moreLabel = new QLabel(QStringLiteral("more"), titleRow);
    moreLabel->setFixedWidth(64);
    moreLabel->setAlignment(Qt::AlignRight | Qt::AlignVCenter);
    moreLabel->setStyleSheet(QStringLiteral("color:#685cff;font-size:14px;font-weight:700;"));
    moreLabel->setVisible(false);

    titleLay->addWidget(moreLabel, 0, Qt::AlignRight | Qt::AlignVCenter);
    hlay->addWidget(list, 1);

    auto updateMoreVisible = [list, model, moreLabel]() {
        const int rowCount = model->rowCount();
        const int vpW = list->viewport()->width();
        if (rowCount <= 0 || vpW <= 0) {
            moreLabel->setVisible(false);
            return;
        }
        const QRect lastR = list->visualRect(model->index(rowCount - 1, 0));
        if (!lastR.isValid()) {
            moreLabel->setVisible(true);
            return;
        }
        const int itemW = HorizontalVoiceDelegate::kCellW;
        const bool rightTrimmed = lastR.right() > vpW;
        moreLabel->setVisible(rightTrimmed);
    };

    QObject::connect(model, &QAbstractItemModel::rowsInserted, section,
        [updateMoreVisible](const QModelIndex&, int, int) { updateMoreVisible(); });
    QObject::connect(model, &QAbstractItemModel::modelReset, section,
        [updateMoreVisible]() { updateMoreVisible(); });
    updateMoreVisible();
    struct ViewportResizeFilter final : QObject {
        std::function<void()> fn;
        explicit ViewportResizeFilter(std::function<void()> f) : fn(std::move(f)) {}
        bool eventFilter(QObject* watched, QEvent* event) override
        {
            Q_UNUSED(watched);
            if (event->type() == QEvent::Resize && fn)
                fn();
            return false;
        }
    };
    auto* filter = new ViewportResizeFilter(updateMoreVisible);
    filter->setParent(section);
    list->viewport()->installEventFilter(filter);

    v->addWidget(titleRow);
    v->addWidget(listWrap, 1);
    section->show();
    m_activeSections.insert(idx, section);
    m_activeSectionModels.insert(idx, model);
}

void CategoriesScrollView::updateVisibleSections()
{
    const qint64 scrollY = static_cast<qint64>(verticalScrollBar()->value() * m_scrollScale);
    const int vpH = viewport()->height();
    const int vpW = viewport()->width();

    if (m_header) {
        const int hy = static_cast<int>(-scrollY);
        m_header->setGeometry(0, hy, vpW, m_headerH);
        m_header->setVisible(true);
    }

    if (m_kindOrder.isEmpty())
        return;

    const int first = qMax(0, static_cast<int>((scrollY - m_headerH - kPreloadPx) / kSectionHeight));
    const int last = qMin(static_cast<int>(m_kindOrder.size()) - 1,
        static_cast<int>((scrollY - m_headerH + vpH + kPreloadPx) / kSectionHeight));
    for (int idx = first; idx <= last; ++idx) {
        if (!m_activeSections.contains(idx))
            materializeSection(idx);
    }

    for (auto it = m_activeSections.begin(); it != m_activeSections.end(); ++it) {
        const int idx = it.key();
        QWidget* section = it.value();
        const qint64 y64 = static_cast<qint64>(m_headerH) + static_cast<qint64>(idx) * kSectionHeight - scrollY;
        const int y = static_cast<int>(qBound<qint64>(-2000000000, y64, 2000000000));
        section->setGeometry(0, y, vpW, kSectionHeight);
    }

    const int rFirst = qMax(0, static_cast<int>((scrollY - m_headerH - kRecyclePx) / kSectionHeight));
    const int rLast = qMin(static_cast<int>(m_kindOrder.size()) - 1,
        static_cast<int>((scrollY - m_headerH + vpH + kRecyclePx) / kSectionHeight));
    QList<int> removeKeys;
    for (auto it = m_activeSections.begin(); it != m_activeSections.end(); ++it) {
        if (it.key() < rFirst || it.key() > rLast)
            removeKeys.push_back(it.key());
    }
    for (int k : removeKeys) {
        m_activeSectionModels.remove(k);
        if (auto* w = m_activeSections.take(k))
            w->deleteLater();
    }
}
