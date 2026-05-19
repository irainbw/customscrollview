#pragma once

#include <QAbstractListModel>

class CommunityVoiceModel final : public QAbstractListModel
{
    Q_OBJECT
public:
    explicit CommunityVoiceModel(QObject* parent = nullptr);

    int rowCount(const QModelIndex& parent = QModelIndex()) const override;
    QVariant data(const QModelIndex& index, int role = Qt::DisplayRole) const override;

    void setVoiceCount(int n);

private:
    int m_count = 0;
};
