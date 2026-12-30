from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from hashlib import sha256
from io import BytesIO

from gi.repository import Gtk, GdkPixbuf, GLib
from PIL import Image, ImageOps, ImageFilter, ImageEnhance

CONFIG = Path.home() / '.config/friday'
DEFAULT = Path(__file__).with_name('madara.png')
DEFAULTS = ('FRIDAY', DEFAULT, 3, 65)


def load():
    try:
        name, file, blur, dark = (CONFIG / 'settings').read_text().splitlines()
        path = CONFIG / Path(file).name if file else DEFAULT
        if name.isprintable() and 0 <= int(blur) <= 20 and 0 <= int(dark) <= 95:
            return name, path, int(blur), int(dark)
    except (OSError, ValueError):
        pass
    return DEFAULTS


def picture(path):
    with Image.open(path) as im:
        if im.width * im.height > 50000000:
            raise ValueError('Please choose a picture under 50 megapixels.')
        im.thumbnail((2560, 2560), Image.Resampling.LANCZOS)
        return ImageOps.exif_transpose(im).convert('RGB')


def render(im, blur, dark):
    radius = blur * max(im.size) / 1600
    if radius:
        im = im.filter(ImageFilter.GaussianBlur(radius))
    return ImageEnhance.Brightness(im).enhance(1 - dark / 100)


def save(name, path, blur, dark, im):
    CONFIG.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = ''
    if path != DEFAULT:
        data = BytesIO()
        im.save(data, 'PNG')
        file = sha256(data.getvalue()).hexdigest() + '.png'
        with NamedTemporaryFile(dir=CONFIG, delete=False) as tmp:
            tmp.write(data.getvalue())
        Path(tmp.name).replace(CONFIG / file)
    with NamedTemporaryFile(dir=CONFIG, mode='w', delete=False) as tmp:
        tmp.write(f'{name}\n{file}\n{blur}\n{dark}\n')
    Path(tmp.name).replace(CONFIG / 'settings')

def apply(window, brand, wall, name, image):
    title = name + ' Terminal'
    window.set_title(title)
    brand.set_markup('   <span foreground="#789aff">◈</span>  ' +
                     GLib.markup_escape_text(title) + '     ')
    provider = Gtk.CssProvider()
    # GTK can defer reading the CSS image until the window is drawn.
    cache = TemporaryDirectory(prefix='friday-')
    png = Path(cache.name) / 'wall.png'
    image.save(png)
    provider.load_from_data(f'#wall {{background-image:url("{png.as_uri()}");}}'.encode())
    context = wall.get_style_context()
    if hasattr(wall, 'background_css'):
        context.remove_provider(wall.background_css)
    context.add_provider(provider, 700)
    wall.background_css = provider
    wall.wallpaper_cache = cache


def initialize(window, brand, wall):
    name, path, blur, dark = load()
    try:
        im = picture(path)
    except (OSError, ValueError, Image.DecompressionBombError):
        im = picture(DEFAULT)
    apply(window, brand, wall, name, render(im, blur, dark))


def edit(window, brand, wall):
    dialog = Gtk.Dialog(title='Appearance', transient_for=window, modal=True)
    dialog.add_buttons('Cancel', Gtk.ResponseType.CANCEL, 'Save', Gtk.ResponseType.OK)
    box = dialog.get_content_area()
    box.set_spacing(10)
    box.set_border_width(18)
    name, path, blur, dark = load()
    entry = Gtk.Entry(max_length=28, text=name)
    box.add(Gtk.Label(label='Terminal name', xalign=0))
    box.add(entry)
    overlay = Gtk.Overlay()
    preview = Gtk.Image()
    overlay.add(preview)
    sample = Gtk.Label(halign=Gtk.Align.START, margin_start=18)
    overlay.add_overlay(sample)
    box.add(overlay)
    row = Gtk.Box(spacing=8)
    box.add(row)
    choose = Gtk.Button(label='Choose picture…')
    reset = Gtk.Button(label='Restore defaults')
    row.add(choose)
    row.pack_end(reset, False, False, 0)

    def slider(label, limit, value):
        box.add(Gtk.Label(label=label, xalign=0))
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, limit, 1)
        scale.set_value(value)
        box.add(scale)
        return scale

    amount = slider('Blur', 20, blur)
    shade = slider('Darkness (%)', 95, dark)
    error = Gtk.Label(wrap=True, max_width_chars=52, xalign=0)
    box.add(error)
    try:
        source = picture(path)
    except (OSError, ValueError, Image.DecompressionBombError):
        path, source = DEFAULT, picture(DEFAULT)
        error.set_text('Saved picture unavailable. Using Madara.')

    def refresh(*args):
        text = entry.get_text().strip()
        valid = bool(text and text.isprintable())
        dialog.set_response_sensitive(Gtk.ResponseType.OK, valid)
        sample.set_markup('<span foreground="white" font_desc="Monospace Bold 13">user@' +
                          GLib.markup_escape_text(text) + '  ❯  ~\n❯ echo Hello</span>')
        im = render(thumb, amount.get_value(), shade.get_value())
        preview.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_bytes(
            GLib.Bytes.new(im.tobytes()), GdkPixbuf.Colorspace.RGB, False, 8,
            im.width, im.height, im.width * 3))

    thumb = None
    def update():
        nonlocal thumb
        thumb = ImageOps.fit(source, (460, 210), centering=(0.5, 0.5))
        refresh()

    def select(*args):
        nonlocal path, source
        picker = Gtk.FileChooserDialog(title='Choose wallpaper', transient_for=dialog,
                                       action=Gtk.FileChooserAction.OPEN)
        picker.add_buttons('Cancel', Gtk.ResponseType.CANCEL, 'Open', Gtk.ResponseType.OK)
        images = Gtk.FileFilter()
        images.set_name('Images')
        images.add_mime_type('image/*')
        picker.add_filter(images)
        try:
            if picker.run() == Gtk.ResponseType.OK and picker.get_filename():
                chosen = Path(picker.get_filename())
                source = picture(chosen)
                path = chosen
                error.set_text('')
                update()
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            error.set_text(f'Cannot open picture. {exc}')
        finally:
            picker.destroy()

    def restore(*args):
        nonlocal path, source
        path, source = DEFAULT, picture(DEFAULT)
        entry.set_text(DEFAULTS[0])
        amount.set_value(DEFAULTS[2])
        shade.set_value(DEFAULTS[3])
        error.set_text('')
        update()

    update()
    choose.connect('clicked', select)
    reset.connect('clicked', restore)
    entry.connect('changed', refresh)
    for scale in (amount, shade):
        scale.connect('value-changed', refresh)
    dialog.show_all()
    while dialog.run() == Gtk.ResponseType.OK:
        name = entry.get_text().strip()
        blur, dark = int(amount.get_value()), int(shade.get_value())
        try:
            save(name, path, blur, dark, source)
            apply(window, brand, wall, name, render(source, blur, dark))
            break
        except OSError as exc:
            error.set_text(str(exc))
    dialog.destroy()
