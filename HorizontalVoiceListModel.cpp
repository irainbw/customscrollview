#include "HorizontalVoiceListModel.h"

HorizontalVoiceListModel::HorizontalVoiceListModel(QObject* parent)
    : QAbstractListModel(parent)
{
}

void HorizontalVoiceListModel::bind(QVector<VoiceItem>* voices)
{
    beginResetModel();
    m_voices = voices;
    endResetModel();
}

void HorizontalVoiceListModel::appendItem(const VoiceItem& item)
{
    if (!m_voices)
        return;
    const int row = m_voices->size();
    beginInsertRows(QModelIndex(), row, row);
    m_voices->push_back(item);
    endInsertRows();
}

int HorizontalVoiceListModel::rowCount(const QModelIndex& parent) const
{
    if (parent.isValid() || !m_voices)
        return 0;
    return m_voices->size();
}

QVariant HorizontalVoiceListModel::data(const QModelIndex& index, int role) const
{
    if (!index.isValid() || !m_voices || index.row() < 0 || index.row() >= m_voices->size())
        return {};
    const VoiceItem& v = m_voices->at(index.row());
    switch (role) {
    case Qt::DisplayRole:
        return v.audioName;
    case Qt::ToolTipRole:
        return QStringLiteral("%1 — %2").arg(v.audioName, v.author);
    case Qt::DecorationRole:
        return v.image;
    case kAuthorRole:
        return v.author;
    default:
        return {};
    }
}

Qt::ItemFlags HorizontalVoiceListModel::flags(const QModelIndex& index) const
{
    if (!index.isValid())
        return Qt::NoItemFlags;
    return Qt::ItemIsEnabled | Qt::ItemIsSelectable;
}
