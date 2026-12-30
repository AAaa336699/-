# -*- coding: utf-8 -*-
"""
BZT 浏览器
内核：Chromium 140（Qt WebEngine，PySide6 6.12.1）
内核文件位置：本目录下的 engine 文件夹

主页背景：同目录 BZT.png（建议 1920x1080），不存在时自动使用默认渐变背景
"""
import os
import sys
from urllib.parse import quote

BASE = os.path.dirname(os.path.abspath(__file__))
ENGINE_DIR = os.path.join(BASE, "engine")
if os.path.isdir(os.path.join(ENGINE_DIR, "PySide6")):
    sys.path.insert(0, ENGINE_DIR)

from PySide6.QtCore import Qt, QUrl, QSize
from PySide6.QtGui import QKeySequence, QShortcut, QGuiApplication
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit, QProgressBar,
    QWidget, QVBoxLayout, QToolButton, QSizePolicy, QStyle,
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage

BG_NAME = "BZT.png"
SEARCH_URL = "https://www.baidu.com/s?wd="
APP_TITLE = "BZT 浏览器"

STYLE = """
QMainWindow { background: #16181d; }
QToolBar#nav { background: #1c1f26; border: 0px; padding: 6px 10px; spacing: 5px; }
QToolButton { color: #cfd6e4; background: transparent; border: 0px;
              border-radius: 9px; padding: 4px; min-width: 30px; min-height: 28px; }
QToolButton:hover { background: #2a2f3a; }
QToolButton:pressed { background: #343b48; }
QToolButton:disabled { color: #4f5766; }
QLineEdit#addr { background: #2a2f3a; border: 1px solid #343b48; border-radius: 16px;
                 padding: 0 16px; min-height: 32px; color: #e7ecf6; font-size: 13px;
                 selection-background-color: #3f6cff; }
QLineEdit#addr:focus { border: 1px solid #4c8dff; background: #232833; }
QProgressBar { border: 0px; background: #1c1f26; max-height: 3px; }
QProgressBar::chunk { background: #4c8dff; }
"""

HOME_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>主页</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{height:100%;overflow:hidden;font-family:"Microsoft YaHei UI","Segoe UI",system-ui,sans-serif}
#bg{position:fixed;inset:-70px;background-color:#101219;background-position:center;
    background-size:cover;background-repeat:no-repeat;filter:blur(16px) saturate(1.15);transform:scale(1.04)}
#veil{position:fixed;inset:0;background:radial-gradient(120% 110% at 50% 5%,rgba(12,15,24,.30) 0%,rgba(8,10,16,.80) 100%)}
.wrap{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center}
.clock{font-size:clamp(52px,7vw,88px);font-weight:200;color:#fff;letter-spacing:3px;
       text-shadow:0 10px 40px rgba(0,0,0,.6);font-variant-numeric:tabular-nums}
.date{margin-top:10px;font-size:14px;letter-spacing:4px;color:rgba(255,255,255,.66)}
.search{margin-top:44px;width:min(740px,74vw);height:56px;display:flex;align-items:center;gap:10px;
        padding:0 8px 0 24px;border-radius:28px;background:rgba(255,255,255,.10);
        border:1px solid rgba(255,255,255,.20);backdrop-filter:blur(16px);
        box-shadow:0 20px 60px rgba(0,0,0,.40)}
.search input{flex:1;height:100%;border:0;outline:0;background:transparent;color:#fff;font-size:16px}
.search input::placeholder{color:rgba(255,255,255,.50)}
.search button{width:104px;height:44px;border:0;border-radius:22px;cursor:pointer;color:#fff;
               font-size:15px;letter-spacing:1px;background:linear-gradient(135deg,#4c8dff,#7a5cff);
               box-shadow:0 8px 22px rgba(76,141,255,.35)}
.search button:hover{filter:brightness(1.08)}
.links{margin-top:26px;display:flex;flex-wrap:wrap;gap:12px;justify-content:center;max-width:80vw}
.links a{padding:10px 18px;border-radius:14px;text-decoration:none;font-size:14px;color:#e9eef8;
         background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);
         backdrop-filter:blur(10px);transition:all .18s ease}
.links a:hover{background:rgba(255,255,255,.18);transform:translateY(-2px)}
.foot{position:fixed;bottom:16px;width:100%;text-align:center;font-size:12px;
      color:rgba(255,255,255,.38);letter-spacing:1px}
</style>
</head>
<body>
<div id="bg" style="__BGCSS__"></div>
<div id="veil"></div>
<div class="wrap">
  <div class="clock" id="clock">--:--</div>
  <div class="date" id="date"></div>
  <form class="search" onsubmit="return doSearch(event)">
    <input id="q" placeholder="搜索或输入网址，回车直达" autocomplete="off" spellcheck="false" autofocus>
    <button type="submit">搜索</button>
  </form>
  <div class="links">
    <a href="https://www.baidu.com">百度</a>
    <a href="https://www.bilibili.com">哔哩哔哩</a>
    <a href="https://www.zhihu.com">知乎</a>
    <a href="https://github.com">GitHub</a>
    <a href="https://music.163.com">网易云音乐</a>
  </div>
</div>
<div class="foot">__FOOT__</div>
<script>
function pad(n){return (n<10?'0':'')+n}
function tick(){
  var d=new Date();
  document.getElementById('clock').textContent=pad(d.getHours())+':'+pad(d.getMinutes());
  document.getElementById('date').textContent=d.getFullYear()+' 年 '+(d.getMonth()+1)+' 月 '+d.getDate()+' 日  星期'+'日一二三四五六'.charAt(d.getDay());
}
setInterval(tick,1000);tick();
function doSearch(e){
  e.preventDefault();
  var v=document.getElementById('q').value.trim();
  if(!v)return false;
  var url;
  if(/^[a-zA-Z][a-zA-Z0-9+.-]*:\/\//.test(v)){
    url=v;
  }else if(/^[\w-]+(\.[\w-]+)+(:\d+)?(\/.*)?$/.test(v)){
    url='https://'+v;
  }else{
    url='__SEARCH__'+encodeURIComponent(v);
  }
  window.location.href=url;
  return false;
}
</script>
</body>
</html>"""


def build_home_html():
    """读取根目录背景图状态，生成主页 HTML"""
    bg_path = os.path.join(BASE, BG_NAME)
    if os.path.isfile(bg_path):
        bg_css = "background-image:url('" + BG_NAME + "')"
        foot = "背景：" + BG_NAME + "　·　内核：Chromium (Qt WebEngine)"
    else:
        bg_css = ("background-image:linear-gradient(135deg,#151a26 0%,#202842 45%,#131722 100%)")
        foot = "未找到 " + BG_NAME + "，已使用默认背景　·　把图片放到本目录即可自动启用"
    return (HOME_HTML
            .replace("__BGCSS__", bg_css)
            .replace("__SEARCH__", SEARCH_URL)
            .replace("__FOOT__", foot))


class BrowserPage(QWebEnginePage):
    """让网页里 target=_blank 的链接在新窗口打开"""

    def __init__(self, owner):
        super().__init__(owner)
        self._owner = owner

    def createWindow(self, _type):
        return self._owner.new_window().view.page()


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self._home_shown = False
        self.setWindowTitle(APP_TITLE)
        self.resize(1280, 820)
        self.setMinimumSize(880, 560)
        self.setStyleSheet(STYLE)

        self.view = QWebEngineView(self)
        self.view.setPage(BrowserPage(self))

        # 工具栏
        tb = QToolBar("nav", self)
        tb.setObjectName("nav")
        tb.setMovable(False)
        tb.setIconSize(QSize(18, 18))
        self.addToolBar(tb)

        self.back_btn = self._mk_btn(tb, QStyle.SP_ArrowBack, "后退  Alt+←", self._back)
        self.fwd_btn = self._mk_btn(tb, QStyle.SP_ArrowForward, "前进  Alt+→", self._forward)
        self.reload_btn = self._mk_btn(tb, QStyle.SP_BrowserReload, "刷新  F5", self._reload)
        self.home_btn = self._mk_btn(tb, QStyle.SP_DirHomeIcon, "主页  Alt+Home", self.go_home)

        self.addr = QLineEdit(self)
        self.addr.setObjectName("addr")
        self.addr.setPlaceholderText("输入网址或搜索内容，回车直达")
        self.addr.returnPressed.connect(self.on_address)
        self.addr.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        tb.addWidget(self.addr)

        # 主体：细进度条 + 网页视图
        central = QWidget(self)
        lay = QVBoxLayout(central)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.prog = QProgressBar(central)
        self.prog.setMaximumHeight(3)
        self.prog.setTextVisible(False)
        self.prog.hide()
        lay.addWidget(self.prog)
        lay.addWidget(self.view, 1)
        self.setCentralWidget(central)

        # 信号
        self.view.urlChanged.connect(self._on_url_changed)
        self.view.titleChanged.connect(self._on_title)
        self.view.loadProgress.connect(self._on_progress)
        self.view.loadFinished.connect(lambda ok: self.prog.hide())

        for act in (QWebEnginePage.WebAction.Back,
                    QWebEnginePage.WebAction.Forward):
            self.view.page().action(act).changed.connect(self._sync_nav)

        # 快捷键
        QShortcut(QKeySequence("Ctrl+L"), self, activated=self._focus_addr)
        QShortcut(QKeySequence("Alt+Left"), self, activated=self._back)
        QShortcut(QKeySequence("Alt+Right"), self, activated=self._forward)
        QShortcut(QKeySequence("F5"), self, activated=self._reload)
        QShortcut(QKeySequence("Alt+Home"), self, activated=self.go_home)
        QShortcut(QKeySequence("F11"), self, activated=self._toggle_fullscreen)

        self.go_home()

    # ---------- 工具 ----------
    def _mk_btn(self, toolbar, icon_enum, tip, slot):
        btn = QToolButton(self)
        btn.setToolButtonStyle(Qt.ToolButtonIconOnly)
        btn.setIcon(self.style().standardIcon(icon_enum))
        btn.setIconSize(QSize(18, 18))
        btn.setToolTip(tip)
        btn.clicked.connect(slot)
        toolbar.addWidget(btn)
        return btn

    def _sync_nav(self):
        page = self.view.page()
        self.back_btn.setEnabled(page.action(QWebEnginePage.WebAction.Back).isEnabled())
        self.fwd_btn.setEnabled(page.action(QWebEnginePage.WebAction.Forward).isEnabled())

    def _focus_addr(self):
        self.addr.setFocus()
        self.addr.selectAll()

    def _toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    # ---------- 导航 ----------
    def go_home(self):
        self._home_shown = True
        self.view.setHtml(build_home_html(), QUrl.fromLocalFile(BASE + os.sep))
        self.addr.clear()
        self.addr.setPlaceholderText("输入网址或搜索内容，回车直达")

    def _back(self):
        self.view.page().triggerAction(QWebEnginePage.WebAction.Back)

    def _forward(self):
        self.view.page().triggerAction(QWebEnginePage.WebAction.Forward)

    def _reload(self):
        self.view.reload()

    @staticmethod
    def resolve(text):
        t = text.strip()
        if not t:
            return None
        low = t.lower()
        if low.startswith(("http://", "https://", "file://", "about:", "view-source:")):
            return QUrl(t)
        if " " in t or "." not in t:
            return QUrl(SEARCH_URL + quote(t))
        return QUrl("https://" + t)

    def on_address(self):
        url = self.resolve(self.addr.text())
        if url is not None and url.isValid():
            self.view.setUrl(url)

    # ---------- 回调 ----------
    def _on_url_changed(self, url):
        if self._home_shown and url.scheme() == "file":
            self._home_shown = False
            self.addr.clear()
        else:
            self._home_shown = False
            self.addr.setText(url.toString())
            self.addr.setCursorPosition(0)
        self._sync_nav()

    def _on_title(self, title):
        self.setWindowTitle(title + " · " + APP_TITLE if title else APP_TITLE)

    def _on_progress(self, value):
        if 0 < value < 100:
            self.prog.show()
            self.prog.setValue(value)
        else:
            self.prog.hide()

    def new_window(self):
        win = Browser()
        win.show()
        return win


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("BZT Browser")
    win = Browser()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
