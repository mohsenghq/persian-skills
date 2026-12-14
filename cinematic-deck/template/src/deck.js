/* deck.js: the whole content of one presentation. The engine reads nothing else.
   This sample (an isolated backup system) uses every feature once, so copy its patterns.
   Coordinates: a 1600 x 900 map. Boxes, icons and obstacles with center:1 are centre based
   (x, y = centre). Zones, frames, panels, guards and plain obstacles are top-left based.
   Read references/data-model.md in the skill for every field. */
window.DECK = {
  meta: {
    title: 'سامانه پشتیبان‌گیری ایزوله',
    subtitle: 'وضعیت فعلی، معماری هدف و روش اجرا',
    meta: 'کارفرما · مجری · ماه سال',
    brand: ['نام کارفرما', 'نام مجری'],
    lang: 'fa', dir: 'rtl', digits: 'fa'
  },

  world: {
    w: 1600, h: 900,
    frames: [
      { id: 'dc', x: 250, y: 170, w: 950, h: 610, label: 'مرکز داده', f: 'base' }
    ],
    zones: [
      { id: 'zapp', x: 280, y: 200, w: 420, h: 300, name: 'سرورهای کاربردی', label: 'VLAN 10', f: 'zones', k: 'app' },
      { id: 'zbk', x: 760, y: 200, w: 400, h: 300, name: 'پشتیبان', label: 'VLAN 20', tone: 'green', f: 'zones', k: 'bk' },
      { id: 'zmg', x: 280, y: 550, w: 420, h: 200, name: 'مدیریت', label: 'VLAN 30', f: 'zones', k: 'mgmt' },
      { id: 'zof', x: 760, y: 550, w: 400, h: 200, name: 'نسخه آفلاین', label: 'VLAN 40', tone: 'amber', f: 'offline', k: 'off' }
    ],
    nodes: [
      { id: 'web', x: 400, y: 290, w: 170, h: 56, t: 'وب‌سرور', s: 'Nginx · App', f: 'base', k: 'app',
        badges: [{ sym: 'warn', tone: 'amber', f: 'risk', k: 'app' }] },
      { id: 'db', x: 400, y: 410, w: 170, h: 56, t: 'پایگاه داده', s: 'PostgreSQL', f: 'base', k: 'app',
        badges: [{ sym: 'warn', tone: 'amber', f: 'risk', k: 'app' }] },
      { id: 'bk', x: 960, y: 290, w: 190, h: 64, t: 'سرور پشتیبان', s: 'restic · زمان‌بندی شبانه', f: 'zones', k: 'bk', tone: 'green' },
      { id: 'store', x: 960, y: 420, w: 190, h: 56, t: 'مخزن تغییرناپذیر', s: 'S3 Object Lock', f: 'store', k: 'bk', tone: 'green' },
      { id: 'admin', x: 430, y: 650, w: 180, h: 50, t: 'ایستگاه مدیریت', s: '', f: 'zones', k: 'mgmt' },
      { id: 'vault', x: 960, y: 660, w: 190, h: 56, t: 'کپی آفلاین', s: 'دیسک جدا · گاوصندوق', f: 'offline', k: 'off', tone: 'amber' }
    ],
    icons: [
      { id: 'users', type: 'users', x: 100, y: 345, w: 100, h: 84, label: 'کاربران', f: 'base', k: 'users' },
      { id: 'waf', type: 'shield', x: 238, y: 345, w: 44, h: 56, label: 'WAF', f: 'base', k: 'users' },
      { id: 'net', type: 'cloud', x: 980, y: 75, w: 330, h: 110, label: 'اینترنت', f: 'base', k: 'inet' }
    ],
    /* invisible rectangles arrows must avoid (top-left based) */
    obstacles: [],
    /* relations: always component to component. Routed automatically, checked by check.js */
    rels: [
      { id: 'web-waf', a: 'web', b: 'waf', c: 'user', f: 'base', k: 'users' },
      { id: 'waf-users', a: 'waf', b: 'users', c: 'user', f: 'base', k: 'users' },
      { id: 'web-bk', a: 'web', b: 'bk', c: 'green', f: 'backup', k: 'bk', gate: 1 },
      { id: 'db-bk', a: 'db', b: 'bk', c: 'green', f: 'backup', k: 'bk', gate: 1 },
      { id: 'bk-store', a: 'bk', b: 'store', c: 'green', f: 'store', k: 'bk' },
      { id: 'admin-bk', a: 'admin', b: 'bk', c: 'blue', f: 'mgmt', k: 'mgmt', gate: 1, ctx: 'mgmt' },
      /* two alternatives, shown one at a time, so each has its own ctx and may share a corridor */
      { id: 'optA', a: 'store', b: 'vault', c: 'usb', f: 'optA', k: 'off', ctx: 'optA', sym: 'usb' },
      { id: 'optB', a: 'store', b: 'vault', c: 'amber', f: 'optB', k: 'off', ctx: 'optB', sym: 'diode' }
    ],
    /* extra obstacles for one ctx only: here they keep the management arrow out of the app zone */
    guards: { mgmt: [{ x: 280, y: 200, w: 420, h: 300 }] },
    /* short hand-drawn paths: only for decorations or particles that do not link two components */
    manual: [
      { id: 'trunk', d: 'M980,130 L980,168', c: 'red', f: 'inet', k: 'inet' }
    ],
    marks: [
      { type: 'dashrect', x: 275, y: 195, w: 890, h: 560, f: 'flat', nf: 'zones', k: 'app' },
      { type: 'x', x: 980, y: 150, f: 'cut', k: 'inet' },
      { type: 'lock', x: 1075, y: 400, f: 'store', nf: 'unlock', k: 'bk' },
      { type: 'lockopen', x: 1075, y: 400, f: 'unlock', k: 'bk' }
    ],
    /* a side panel with a checklist. ticks appear with tickFlag, the red line with reject.f */
    panels: [
      { id: 'pcheck', x: 1230, y: 210, w: 340, h: 300, title: 'بررسی هر نسخه پشتیبان', f: 'panel', k: 'panel',
        leader: 'M1055,290 L1230,290', tickFlag: 'checks',
        rows: [{ k: 'SHA-256', v: 'هش همه فایل‌ها' }, { k: 'restore test', v: 'بازگردانی آزمایشی' }, { k: 'retention', v: 'نگهداری ۳۰ روز' }],
        reject: { f: 'reject', title: 'نسخه ۱۴: هش نامعتبر', sub: 'رد شد، هشدار ثبت شد' } }
    ],
    /* tags: one or two words of technology, shown only in scene s while flag f is on */
    tags: [
      { id: 'tg-flat', x: 720, y: 188, t: 'یک شبکه تخت · همه به همه دسترسی دارند', c: 'red', f: 'flat', s: 1 },
      { id: 'tg-risk', x: 400, y: 470, t: 'باج‌افزار به نسخه پشتیبان هم می‌رسد', c: 'amber', f: 'risk', s: 1 },
      { id: 'tg-vlan', x: 730, y: 188, t: 'VLAN · فایروال', c: 'blue', f: 'zones', s: 2 },
      { id: 'tg-pull', x: 730, y: 530, t: 'فقط سرور پشتیبان اتصال را آغاز می‌کند', c: 'green', f: 'backup', s: 3 },
      { id: 'tg-lock', x: 960, y: 470, t: 'حذف و تغییر تا ۳۰ روز ممکن نیست', c: 'green', f: 'store', s: 3 },
      { id: 'tg-optA', x: 960, y: 768, t: 'گزینه الف · USB دستی', c: 'amber', f: 'optA', s: 4 },
      { id: 'tg-optB', x: 960, y: 768, t: 'گزینه ب · انتقال یک‌طرفه خودکار', c: 'amber', f: 'optB', s: 4 },
      { id: 'tg-cut', x: 830, y: 150, t: 'بدون اینترنت', c: 'green', f: 'cut', s: 2 }
    ]
  },

  /* particles. p: path ids (rels or manual). chain: one particle runs the paths in order.
     rev: runs backwards. burst: ring at the end. cut: stops and bursts at this fraction.
     lose: share of particles that fade out midway. sc: scenes where the flow runs */
  flows: [
    { p: ['trunk'], f: 'inet', c: 'red', every: 420, dur: 900, sc: [1] },
    { p: ['web-waf', 'waf-users'], f: 'base', c: 'user', every: 1100, dur: 1100, chain: 1, sc: [1] },
    { p: ['db-bk', 'web-bk'], f: 'backup', c: 'green', every: 700, dur: 1500, sc: [3] },
    { p: ['bk-store'], f: 'store', c: 'green', every: 900, dur: 900, sc: [3] },
    { p: ['admin-bk'], f: 'mgmt', c: 'blue', every: 1400, dur: 1500, sc: [2] },
    { p: ['optA'], f: 'optA', c: 'amber', every: 2200, dur: 2000, sc: [4] },
    { p: ['optB'], f: 'optB', c: 'amber', every: 500, dur: 1500, lose: .2, sc: [4] }
  ],

  /* a square token that follows relations and lights each component it reaches */
  tours: [
    { f: 'tour', sc: [5], hops: [['db-bk', 'bk'], ['bk-store', 'store'], ['optB', 'vault']] }
  ],

  scenes: [
    { short: 'عنوان', overlay: 'title', cam: [0, 0, 1600, 900], beats: [{ on: ['title'] }] },

    { short: 'وضعیت فعلی',
      title: 'وضعیت فعلی: پشتیبان در همان شبکه سرورها',
      text: 'همه سرورها در یک شبکه‌اند و نسخه پشتیبان از هر سروری قابل دسترس است.',
      cam: [-20, 0, 1280, 900],
      beats: [{ on: ['base', 'inet'], off: ['title'] }, { on: ['risk'] }, { on: ['flat'] }],
      notes: [
        { x: 505, y: 255, from: 1, title: 'ریسک اصلی',
          note: ['اگر یک سرور به باج‌افزار آلوده شود، نسخه‌های پشتیبان هم رمز یا حذف می‌شوند.'],
          tech: ['دسترسی نوشتن روی مقصد پشتیبان از همه سرورها باز است.'],
          arch: ['پشتیبان و تولید در یک VLAN هستند.'] }
      ],
      presenter: 'فقط وضعیت را نشان بدهید، راه‌حل در بخش بعد.' },

    { short: 'تفکیک شبکه',
      title: 'تفکیک شبکه: هر گروه از سرورها در زون جداگانه',
      text: 'ارتباط بین زون‌ها فقط از فایروال و فقط برای موارد مجاز برقرار است.',
      cam: [180, 60, 1080, 740],
      beats: [{ on: ['zones'], off: ['flat', 'risk'] }, { on: ['mgmt'] }, { on: ['cut'], off: ['inet'] }],
      focus: ['app', 'bk', 'mgmt', 'users', 'inet'],
      notes: [
        { x: 1130, y: 250, from: 0, title: 'روش پیاده‌سازی',
          table: [['VLAN', 'جدا کردن شبکه', 'دیوار بین اتاق‌ها'], ['ACL', 'اجازه فقط برای پورت‌های لازم', 'نگهبان در']],
          note: ['تغییر IP سرورها لازم نیست، فقط مسیرها عوض می‌شوند.'] }
      ] },

    { short: 'پشتیبان‌گیری',
      title: 'پشتیبان‌گیری: کشیدن داده از سرورها به زون پشتیبان',
      text: 'سرورها به مخزن پشتیبان دسترسی ندارند. سرور پشتیبان داده را می‌خواند و قفل می‌کند.',
      cam: [560, 150, 1040, 585],
      beats: [{ on: ['backup', 'store'] }, { on: ['panel'] }, { on: ['checks'] }, { on: ['reject', 'unlock'] }],
      focus: ['app', 'bk', 'panel'],
      notes: [
        { x: 1090, y: 360, from: 0, title: 'تغییرناپذیری',
          note: ['حتی مدیر سیستم تا پایان دوره نگهداری نمی‌تواند نسخه را حذف کند.'],
          tech: ['S3 Object Lock در حالت compliance.'],
          risk: ['اگر ساعت سرور دستکاری شود، دوره نگهداری زودتر تمام می‌شود.', 'حجم ذخیره‌سازی بیشتری لازم است.'],
          riskTitle: 'محدودیت‌ها',
          riskFirst: 1 }
      ] },

    { short: 'نسخه آفلاین',
      title: 'نسخه آفلاین: دو گزینه برای انتقال',
      text: 'یک کپی بیرون از شبکه نگه داشته می‌شود. روش انتقال آن تصمیم کارفرماست.',
      cam: [560, 250, 1040, 585],
      beats: [{ on: ['offline'], off: ['panel', 'checks', 'reject'] }, { on: ['optA'] }, { on: ['optB'], off: ['optA'] }, { on: ['compare'] }],
      focus: ['bk', 'off'],
      notes: [
        { x: 1075, y: 545, from: 1, title: 'گزینه الف: USB دستی', note: ['هفته‌ای یک بار، با حضور دو نفر.'] },
        { x: 1110, y: 545, from: 2, title: 'گزینه ب: انتقال یک‌طرفه', note: ['خودکار، بدون مسیر برگشت.'], terms: ['VLAN'] }
      ] },

    { short: 'معماری نهایی',
      title: 'معماری نهایی: مسیر کامل یک نسخه پشتیبان',
      text: 'از پایگاه داده تا کپی آفلاین، هر مرحله در زون خودش.',
      cam: [0, 0, 1600, 900],
      beats: [{ on: ['tour'], off: ['compare'] }] },

    { short: 'مقایسه', title: 'مقایسه وضعیت فعلی و معماری هدف', text: 'دسته را بکشید.', overlay: 'compare', beats: [{ on: ['cmp'], off: ['tour'] }] },
    { short: 'تصمیم‌ها', title: 'موارد نیازمند تصمیم کارفرما', text: '', overlay: 'decide', beats: [{ on: ['decide'], off: ['cmp'] }] }
  ],

  /* compare overlay: the map at the end of scene `before` and the end of scene `after` */
  compare: {
    before: 1, after: 4, labels: ['وضعیت فعلی', 'معماری هدف'],
    rows: [['شبکه', 'یک شبکه تخت', 'زون‌های جدا'], ['پشتیبان', 'قابل حذف از هر سرور', 'تغییرناپذیر و آفلاین']]
  },
  /* a small table card shown while flag f is on */
  card: { f: 'compare', rows: [['', 'گزینه الف', 'گزینه ب'], ['روش', 'USB دستی', 'یک‌طرفه خودکار'], ['تناوب', 'هفتگی', 'روزانه']] },
  /* decision cards. opts may be strings or [option, example]. rec: index of the proposal or -1 */
  decisions: [
    { q: 'روش انتقال نسخه آفلاین', opts: ['گزینه الف: USB دستی', 'گزینه ب: انتقال یک‌طرفه'], rec: -1 },
    { q: 'تناوب', opts: [['دوره‌ای', 'نمونه: هر شب ساعت ۲'], ['بر اساس حجم', 'نمونه: هر ۱۰۰ گیگابایت']], rec: -1, note: 'قابل ترکیب' }
  ],

  /* plain explanations of technical terms. [match, label, explanation]. A popover lists, at its
     end, the terms found in its own text, but only in the first scene whose popovers mention the
     term. A note can repeat one elsewhere with terms: ['VLAN']. Latin matches are whole words. */
  glossary: [
    ['VLAN', 'VLAN', 'تقسیم یک شبکه فیزیکی به چند شبکه منطقی جدا، بدون کابل‌کشی جدید.'],
    ['ACL', 'ACL', 'فهرست قوانین اجازه یا منع ارتباط بر اساس مبدا، مقصد و پورت.'],
    ['S3 Object Lock', 'S3 Object Lock', 'قابلیتی که حذف یا تغییر فایل را تا تاریخ مشخص، حتی برای مدیر سیستم، ناممکن می‌کند.'],
    ['compliance', 'compliance', 'حالت سخت‌گیرانه Object Lock که هیچ حسابی نمی‌تواند آن را لغو کند.'],
    ['باج‌افزار', 'باج‌افزار', 'بدافزاری که فایل‌ها را رمز می‌کند و برای بازگرداندن آن‌ها پول می‌خواهد.']
  ],

  /* optional hook for drawings the generic parts cannot express. api: el, g, txt, sym, colors,
     routes, world, defs, vis. Use vis({f, k}, cls) so the drawing obeys flags and focus. */
  custom: function (api) {}
};
