#pragma once

#include "VoiceFeedTypes.h"

#include <QAbstractScrollArea>
#include <QHash>
#include <QMap>
#include <QString>
#include <QVector>

class HorizontalVoiceListModel;

class CategoriesScrollView final : public QAbstractScrollArea
{
    Q_OBJECT
public:
    explicit CategoriesScrollView(QWidget* parent = nullptr);

    void setHeaderWidget(QWidget* header);

    /// 当前已出现的 kind 行数（每个 kind 一行）。
    int kindCount() const { return static_cast<int>(m_kindOrder.size()); }

    /// 向 `item.kind` 对应分区追加一条；尚无该 kind 时新建一行并排在末尾。
    void appendVoice(const VoiceItem& item);

    /// 批量追加；每一项的 `VoiceItem::kind` 决定归属分区（同 `appendVoice`）。
    void appendVoices(const QVector<VoiceItem>& voices);

    /// 覆盖某一 kind 的列表；kind 取 `voices.first().kind`（`voices` 为空则忽略）。
    void setVoices(const QVector<VoiceItem>& voices);

    /// 清空后按分段重建：每段非空向量的 kind 取 `first().kind`；`m_kindOrder` 按各 kind **首次出现**顺序；同 kind 多段会合并。
    void setVoices(const QVector<QVector<VoiceItem>>& chunks);

protected:
    void resizeEvent(QResizeEvent* event) override;
    void scrollContentsBy(int dx, int dy) override;

private:
    int rowIndexForKind(int kind) const;
    QString effectiveSectionTitle(int row) const;
    QVector<VoiceItem>* mutableVoicesAtRow(int row);

    void updateScrollBarRange();
    void updateVisibleSections();
    void notifySectionCountChanged();
    void materializeSection(int idx);
    void invalidateSectionVisual(int index);
    qint64 contentHeight() const;

    QWidget* m_header = nullptr;
    int m_headerH = 0;
    QHash<int, QVector<VoiceItem>> m_voicesByKind;
    QVector<int> m_kindOrder;
    QMap<int, QWidget*> m_activeSections;
    QMap<int, HorizontalVoiceListModel*> m_activeSectionModels;

    double m_scrollScale = 1.0;

    static constexpr int kSectionHeight = 226;
    static constexpr int kPreloadPx = 600;
    static constexpr int kRecyclePx = 1500;
    static constexpr int kInt32Max = 2'147'483'647;
};
