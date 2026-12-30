#!/usr/bin/python3
import gi, os, io, time, math, shutil, subprocess, threading, re, sys
from pathlib import Path
gi.require_version('Gtk','3.0')
gi.require_version('Vte','2.91')
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf,Vte,Pango
import cairo
import appearance
base=Path(__file__).resolve().parent
w=Gtk.Window(title='FRIDAY Terminal')
w.set_wmclass('friday','Friday')
w.set_default_size(1440,810)
w.set_icon_name('utilities-terminal')
w.connect('destroy',Gtk.main_quit)
bar=Gtk.HeaderBar()
w.set_titlebar(bar)
css=Gtk.CssProvider()
css.load_from_data(b"""
window,headerbar {background:#090812;color:white;border:0;box-shadow:none}
headerbar {padding:0 14px;min-height:48px;font:bold 16px Ubuntu}
button {background:transparent;color:#f9f5ff;border:none;box-shadow:none;padding:4px 10px}
button:hover {background:#211631}
.selected {background:linear-gradient(#31204c,#110d20);border-radius:12px 12px 0 0;box-shadow:inset 0 3px #c078ff}
notebook,stack,vte-terminal {background:transparent;border:none}
#wall {border:2px solid #583477;border-radius:15px;background-color:#090812;background-size:cover;background-position:center}
""")
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,600)
wall=Gtk.Box();wall.set_name('wall');wall.set_border_width(9);w.add(wall)
book=Gtk.Notebook(show_tabs=False,show_border=False)
book.set_margin_start(43);book.set_margin_top(32);book.set_margin_bottom(22);book.set_margin_end(24)
wall.pack_start(book,True,True,0)
def button(parent,name,fn):
    b=Gtk.Button(label=name,always_show_image=True);b.connect('clicked',lambda *_:fn());parent.pack_start(b,False,False,0);return b
left=Gtk.Box();bar.pack_start(left)
for col,action in [('#ff4052',w.close),('#ffba25',w.iconify),('#00d053',lambda:w.unmaximize() if w.is_maximized() else w.maximize())]:
    b=button(left,'●',action);b.get_child().set_markup(f'<span foreground="{col}" size="19000">●</span>')
brand=Gtk.Label();left.add(brand)
appearance.initialize(w,brand,wall)
tabs=Gtk.Box();bar.pack_start(tabs)
def sync(book,current,n):
    for box in tabs.get_children():
        style=box.get_style_context()
        (style.add_class if box.term==current else style.remove_class)('selected')
    GLib.idle_add(lambda: current.grab_focus() if active()==current else False)
book.connect('switch-page',sync)
def rgba(v):
    a=Gdk.RGBA();a.parse(v);return a
def active():return book.get_nth_page(book.get_current_page())
def close(t):
    n=book.page_num(t)
    if n<0:return
    dlg=Gtk.MessageDialog(transient_for=w,modal=True,buttons=Gtk.ButtonsType.OK_CANCEL,text='Close this shell and its running commands?')
    ok=dlg.run()==Gtk.ResponseType.OK;dlg.destroy()
    if ok and book.page_num(t)>=0:book.remove_page(book.page_num(t))
def new(*args):
    t=Vte.Terminal()
    t.set_clear_background(False)
    palette='1b1929 ff7989 81ffaa ffe68a 84baff f7a1ff 65edff f4f5ff 9997b0 ff8c96 95ffb1 fff29c 91caff ffabfa 86faff ffffff'
    t.set_colors(rgba('#ffffff'),rgba('rgba(5,4,13,0.26)'),[rgba('#'+v) for v in palette.split()])
    t.set_color_highlight(rgba('#674aa0'))
    t.set_color_highlight_foreground(rgba('#ffffff'))
    t.set_allow_hyperlink(True)
    t.connect('button-press-event',context_menu)
    t.set_font(Pango.FontDescription('Ubuntu Mono 16'))

    t.set_color_foreground(rgba('#ffffff'));t.set_color_cursor(rgba('#decaff'))
    t.set_scrollback_lines(20000)
    t.set_cell_height_scale(1.16)
    box=Gtk.Box();box.term=t;tabs.add(box)
    title=button(box,'❯_  ~',lambda:book.set_current_page(book.page_num(t)))
    title.get_child().set_ellipsize(Pango.EllipsizeMode.START)
    title.get_child().set_max_width_chars(24);title.get_child().set_width_chars(15)
    button(box,'×',lambda:close(t));box.show_all()
    t.connect('window-title-changed',lambda *_:title.set_label('❯_   '+(t.get_window_title() or '~')))
    t.connect('child-exited',lambda *_:book.remove_page(book.page_num(t)) if book.page_num(t)>=0 else None)
    t.tab=box
    book.append_page(t,None);t.show();book.set_current_page(book.page_num(t));t.grab_focus()
    t.spawn_async(Vte.PtyFlags.DEFAULT,str(Path.home()),['/bin/bash','--rcfile',str(base/'bashrc'),'-i'],None,GLib.SpawnFlags.DEFAULT,None,None,-1,None,None,None)
book.connect('page-removed',lambda *_:w.destroy() if not book.get_n_pages() else None)
pressed=set()
guard=True
def release(_,e):
    pressed.discard(e.hardware_keycode)
    return False
def reset(*_):
    pressed.clear()
    return False
w.connect('key-release-event',release)
w.connect('focus-out-event',reset)
def context_menu(t,e):
    if e.button!=3 or e.state&Gdk.ModifierType.CONTROL_MASK:return False
    m=Gtk.Menu()
    for name,fn in [('Copy',lambda:t.copy_clipboard_format(Vte.Format.TEXT)),('Paste',t.paste_clipboard),('Select all',t.select_all),('Find',search),('New tab',new)]:
        item=Gtk.MenuItem(label=name)
        item.connect('activate',lambda _,f=fn:f())
        m.append(item)
    t.popup=m;m.show_all();m.popup_at_pointer(e)
    return True
def key(_,e):
    t=active();k=(Gdk.keyval_name(e.keyval) or '').lower()
    if t is None:return False
    ctrl=e.state&Gdk.ModifierType.CONTROL_MASK
    shift=e.state&Gdk.ModifierType.SHIFT_MASK
    if e.hardware_keycode and ((guard and not ctrl and Gdk.keyval_to_unicode(e.keyval)>=32) or (ctrl and shift and k in ('v','t','w','n','f'))):
        if e.hardware_keycode in pressed:return True
        pressed.add(e.hardware_keycode)
    if ctrl and k in ('page_up','page_down'):
        book.set_current_page((book.get_current_page()+(1 if k=='page_down' else -1))%book.get_n_pages());return True
    if ctrl and shift and k=='n':
        subprocess.Popen([sys.executable,str(base/'terminal.py')]);return True
    if ctrl and shift and k=='f':search();return True
    if e.state&Gdk.ModifierType.CONTROL_MASK:
        if e.state&Gdk.ModifierType.SHIFT_MASK:
            actions={'t':new,'w':lambda:close(t),'c':lambda:t.copy_clipboard_format(Vte.Format.TEXT),'v':t.paste_clipboard}
            if k in actions:actions[k]();return True
        if k in ('plus','equal','minus','0'):
            t.set_font_scale(1 if k=='0' else max(.5,min(3,t.get_font_scale()+(-.1 if k=='minus' else .1))))
            return True
    return False
w.connect('key-press-event',key)
book.connect('page-removed',lambda _,t,n:t.tab.destroy())
plus=Gtk.Box();bar.pack_start(plus);button(plus,'＋',new)
def search():
    dlg=Gtk.Dialog(title='Search terminal',transient_for=w,modal=True)
    entry=Gtk.Entry(activates_default=True);dlg.get_content_area().add(entry)
    dlg.add_button('Find',Gtk.ResponseType.OK);dlg.set_default_response(Gtk.ResponseType.OK);dlg.show_all()
    if dlg.run()==Gtk.ResponseType.OK and entry.get_text():
        t=active();t.search_set_regex(Vte.Regex.new_for_search(GLib.regex_escape_string(entry.get_text()),-1,0x400),0)
        t.search_set_wrap_around(True);t.search_find_previous()
    dlg.destroy()
right=Gtk.Box();bar.pack_end(right)
button(right,'',search).set_image(Gtk.Image.new_from_icon_name('edit-find-symbolic',Gtk.IconSize.LARGE_TOOLBAR))
def menu():
    pop=Gtk.Popover.new(more);items=Gtk.Box(orientation=Gtk.Orientation.VERTICAL);pop.add(items)
    button(items,"Appearance…",lambda:(pop.popdown(),appearance.edit(w,brand,wall)))
    for name,f in [('Zoom in',1.1),('Zoom out',.9),('Reset zoom',0)]:
        button(items,name,lambda f=f:active().set_font_scale(active().get_font_scale()*f if f else 1))
    toggle=Gtk.CheckButton(label='Block held letter repeats')
    toggle.set_active(guard)
    def change(b):
        global guard
        guard=b.get_active();reset()
    toggle.connect('toggled',change);items.add(toggle)
    button(items,'Close tab',lambda:close(active()));more.popup=pop;pop.show_all()
more=button(right,'',menu);more.set_image(Gtk.Image.new_from_icon_name('open-menu-symbolic',Gtk.IconSize.LARGE_TOOLBAR))
new();w.show_all()
Gtk.main()
