#include "HorizontalVoiceDelegate.h"
#include "HorizontalVoiceListModel.h"

#include <QFontMetrics>
#include <QPainter>
#include <QStyle>
#include <QStyleOptionViewItem>

namespace {
constexpr int kImgH = 100;
constexpr int kRadius = 8;
constexpr int kTextPad = 6;
}

HorizontalVoiceDelegate::HorizontalVoiceDelegate(QObject* parent)
    : QStyledItemDelegate(parent)
{
}

QSize HorizontalVoiceDelegate::sizeHint(const QStyleOptionViewItem& option, const QModelIndex& index) const
{
    Q_UNUSED(option)
    Q_UNUSED(index)
    return QSize(kCellW, kCellH);
}

void HorizontalVoiceDelegate::paint(QPainter* painter, const QStyleOptionViewItem& option, const QModelIndex& index) const
{
    if (!index.isValid())
        return;

    painter->save();
    painter->setRenderHint(QPainter::Antialiasing);

    const QRect cell = option.rect;
    const QRect card(0, 0, kCellW, kCellH);
    painter->translate(cell.x() + (cell.width() - kCellW) / 2, cell.y() + (cell.height() - kCellH) / 2);

    const bool hovered = option.state & QStyle::State_MouseOver;
    const bool selected = option.state & QStyle::State_Selected;

    QColor border = QColor(QStringLiteral("#3d3d45"));
    if (selected)
        border = QColor(QStringLiteral("#685cff"));
    else if (hovered)
        border = QColor(QStringLiteral("#5a5a68"));

    painter->setPen(border);
    painter->setBrush(QColor(QStringLiteral("#2a2a30")));
    painter->drawRoundedRect(card.adjusted(0, 0, -1, -1), kRadius, kRadius);

    const QPixmap pm = index.data(Qt::DecorationRole).value<QPixmap>();
    const QRect imgR(kTextPad, kTextPad, kCellW - 2 * kTextPad, kImgH);
    if (!pm.isNull()) {
        const QPixmap scaled = pm.scaled(imgR.size(), Qt::KeepAspectRatioByExpanding, Qt::SmoothTransformation);
        painter->setClipRect(imgR);
        painter->drawPixmap(imgR.x() + (imgR.width() - scaled.width()) / 2,
            imgR.y() + (imgR.height() - scaled.height()) / 2, scaled);
        painter->setClipping(false);
    } else {
        painter->setPen(QColor(QStringLiteral("#555")));
        painter->setBrush(QColor(QStringLiteral("#1e1f24")));
        painter->drawRoundedRect(imgR, 4, 4);
    }

    const QString audio = index.data(Qt::DisplayRole).toString();
    const QString author = index.data(HorizontalVoiceListModel::kAuthorRole).toString();

    painter->setPen(QColor(QStringLiteral("#e8e8ec")));
    QFont f = painter->font();
    f.setPointSize(10);
    f.setBold(true);
    painter->setFont(f);
    const QRect titleR(kTextPad, kImgH + kTextPad, kCellW - 2 * kTextPad, 22);
    const QFontMetrics fm(f);
    const QString elAudio = fm.elidedText(audio, Qt::ElideRight, titleR.width());
    painter->drawText(titleR, Qt::AlignLeft | Qt::AlignVCenter | Qt::TextSingleLine, elAudio);

    f.setBold(false);
    f.setPointSize(9);
    painter->setFont(f);
    painter->setPen(QColor(QStringLiteral("#9a9aa8")));
    const QRect subR(kTextPad, kImgH + kTextPad + 20, kCellW - 2 * kTextPad, 18);
    const QFontMetrics fm2(f);
    const QString elAuthor = fm2.elidedText(author, Qt::ElideRight, subR.width());
    painter->drawText(subR, Qt::AlignLeft | Qt::AlignVCenter | Qt::TextSingleLine, elAuthor);

    painter->restore();
}
