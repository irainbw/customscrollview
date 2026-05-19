#pragma once

#include <QStyledItemDelegate>

class CommunityVoiceDelegate final : public QStyledItemDelegate
{
    Q_OBJECT
public:
    explicit CommunityVoiceDelegate(QObject* parent = nullptr);

    void paint(QPainter* painter, const QStyleOptionViewItem& option, const QModelIndex& index) const override;
    QSize sizeHint(const QStyleOptionViewItem& option, const QModelIndex& index) const override;

    static constexpr int kCardW = 110;
    static constexpr int kCardH = 188;
};
