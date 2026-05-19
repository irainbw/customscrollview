#include "CommunityVoiceModel.h"

CommunityVoiceModel::CommunityVoiceModel(QObject* parent)
    : QAbstractListModel(parent)
    , m_count(12'000)
{
}

int CommunityVoiceModel::rowCount(const QModelIndex& parent) const
{
    if (parent.isValid())
        return 0;
    return m_count;
}

QVariant CommunityVoiceModel::data(const QModelIndex& index, int role) const
{
    if (!index.isValid() || role != Qt::DisplayRole)
        return {};
    return QStringLiteral("Comm %1").arg(index.row());
}

void CommunityVoiceModel::setVoiceCount(int n)
{
    beginResetModel();
    m_count = qMax(0, n);
    endResetModel();
}
