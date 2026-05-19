cmake_minimum_required(VERSION 3.16)
project(EVWHomeLayout LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)
set(CMAKE_AUTOUIC ON)

if(DEFINED ENV{QTDIR} AND EXISTS "$ENV{QTDIR}")
    list(PREPEND CMAKE_PREFIX_PATH "$ENV{QTDIR}")
else()
    set(QT_PREFIX "G:/Qt5/5.15.2/msvc2019_64" CACHE PATH "Qt5 x64 根目录（应为 .../msvc2019_64 等）")
    if(EXISTS "${QT_PREFIX}")
        list(PREPEND CMAKE_PREFIX_PATH "${QT_PREFIX}")
    endif()
endif()

find_package(QT NAMES Qt5 REQUIRED COMPONENTS Widgets)
find_package(Qt${QT_VERSION_MAJOR} REQUIRED COMPONENTS Widgets)

add_executable(evw_home
    main.cpp
    MainWindow.cpp
    MainWindow.h
    CategoriesScrollView.cpp
    CategoriesScrollView.h
    VoiceFeedTypes.h
    HorizontalVoiceListModel.cpp
    HorizontalVoiceListModel.h
    HorizontalVoiceDelegate.cpp
    HorizontalVoiceDelegate.h
    CommunityVoiceModel.cpp
    CommunityVoiceModel.h
    CommunityVoiceDelegate.cpp
    CommunityVoiceDelegate.h
)

target_link_libraries(evw_home PRIVATE Qt${QT_VERSION_MAJOR}::Widgets)

# MSVC 默认可能按本地代码页解析源码；工程含中文与 Unicode 符号时需 UTF-8，避免 C4819/C2001。
if(MSVC)
    target_compile_options(evw_home PRIVATE /utf-8)
endif()
