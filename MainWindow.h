/*
 * @Description: 
 * @Author: wangjiajun
 * @Date: 2026-03-26 09:11:19
 * @LastEditTime: 2026-03-27 17:07:07
 * @FilePath: MainWindow.h
 */
#pragma once

#include <QMainWindow>

class MainWindow final : public QMainWindow
{
    Q_OBJECT

public:
    explicit MainWindow(QWidget* parent = nullptr);

private:
    QWidget* buildTitleBar();
    QWidget* buildSidebar();
    QWidget* buildCenterColumn();
    QWidget* buildRightPanel();
};
