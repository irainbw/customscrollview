#pragma once

#include "VoiceFeedTypes.h"

#include <QAbstractListModel>

/// 绑定到某一 kind 分区下的 `QVector<VoiceItem>`（数据由 CategoriesScrollView 持有）。
class HorizontalVoiceListModel final : public QAbstractListModel
{
    Q_OBJECT
public:
    explicit HorizontalVoiceListModel(QObject* parent = nullptr);

    void bind(QVector<VoiceItem>* voices);

    /// 向已 bind 的 vector 尾部追加一项。
    void appendItem(const VoiceItem& item);

    int rowCount(const QModelIndex& parent = QModelIndex()) const override;
    QVariant data(const QModelIndex& index, int role = Qt::DisplayRole) const override;
    Qt::ItemFlags flags(const QModelIndex& index) const override;

    static constexpr int kAuthorRole = Qt::UserRole + 1;

private:
    QVector<VoiceItem>* m_voices = nullptr;
};
