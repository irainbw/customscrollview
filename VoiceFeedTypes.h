#pragma once

#include <QPixmap>
#include <QString>
#include <QVector>

/// 横向语音条目中的一项（含交互状态所需展示数据，由 QListView + delegate 呈现）。
struct VoiceItem final {
    int kind = 0;
    QString author;
    QString audioName;
    QPixmap image;
};

/// 分区标题与 kind 的显示关系：`"test"` 与 kind 数字拼接（如 test0、test1）。
inline QString displayTitleForKind(int kind)
{
    return QStringLiteral("test%1").arg(kind);
}
