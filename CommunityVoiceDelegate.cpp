#include "CommunityVoiceDelegate.h"

#include <QPainter>
#include <QStyle>
#include <QStyleOptionViewItem>

namespace {
constexpr int kRadius = 8;
}

CommunityVoiceDelegate::CommunityVoiceDelegate(QObject* parent)
    : QStyledItemDelegate(parent)
{
}

QSize CommunityVoiceDelegate::sizeHint(const QStyleOptionViewItem& option, const QModelIndex& index) const
{
    Q_UNUSED(option)
    Q_UNUSED(index)
    return QSize(kCardW, kCardH);
}

void CommunityVoiceDelegate::paint(QPainter* painter, const QStyleOptionViewItem& option, const QModelIndex& index) const
{
    if (!index.isValid())
        return;

    painter->save();
    painter->setRenderHint(QPainter::Antialiasing);

    QRect r = option.rect;
    r = QRect(r.x() + (r.width() - kCardW) / 2, r.y() + (r.height() - kCardH) / 2, kCardW, kCardH);

    painter->setPen(QColor(QStringLiteral("#3d3d45")));
    painter->setBrush(QColor(QStringLiteral("#2a2a30")));
    painter->drawRoundedRect(r, kRadius, kRadius);

    if (option.state & QStyle::State_Selected) {
        painter->setPen(QColor(QStringLiteral("#685cff")));
        painter->setBrush(Qt::NoBrush);
        painter->drawRoundedRect(r.adjusted(1, 1, -1, -1), kRadius, kRadius);
    }

    const QString text = index.data(Qt::DisplayRole).toString();
    painter->setPen(QColor(QStringLiteral("#e8e8ec")));
    painter->drawText(r, Qt::AlignCenter, text);

    painter->restore();
}
