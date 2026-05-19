#pragma once

#include <QStyledItemDelegate>

class HorizontalVoiceDelegate final : public QStyledItemDelegate
{
    Q_OBJECT
public:
    explicit HorizontalVoiceDelegate(QObject* parent = nullptr);

    void paint(QPainter* painter, const QStyleOptionViewItem& option, const QModelIndex& index) const override;
    QSize sizeHint(const QStyleOptionViewItem& option, const QModelIndex& index) const override;

    static constexpr int kCellW = 110;
    static constexpr int kCellH = 162;
};
