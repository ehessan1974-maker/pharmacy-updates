# -*- coding: utf-8 -*-
"""
جسر قاعدة البيانات — Apotheca (نسخة أكسس HTML) — v125
=====================================================
جديد في v125 (ذرية الكتابة — لا كتابة جزئية ولا تكرار عند إعادة المحاولة):
  * عند فشل أي صف داخل دفعة INSERT أو أي عنصر داخل UPDATE أو DELETE تُلغى
    المعاملة كاملة (rollback) وترتفع رسالة صريحة تحمل رقم الصف الفاشل وعبارة
    «لم يُكتب أي صف» — سابقاً كانت الصفوف المنفذة قبل الفشل تبقى في معاملة
    مفتوحة على الاتصال المشترك، فتُسقط بصمت داخل commit() لأي عملية كتابة
    تالية (فاتورة جزئية تظهر في أكسس)، ثم يعيد طابور البرنامج إرسال المجموعة
    كاملة فتُدرج من جديد → تكرار صفوف المبيعات/المشتريات.
  * قبل كل دفعة كتابة يُجرى rollback احترازي لتنظيف أي معاملة متروكة من
    فشل قديم (لا يضر إن لم توجد معاملة مفتوحة).
  * الذرية الكاملة مضمونة عبر pyodbc/ODBC (السائقة)؛ عبر adodbapi/OLE DB
    يكون التراجع بجهدٍ ممكن (الاستدعاءات محاطة بtry) — وفي أسوأ الحال يبقى
    السلوك كما كان، بلا أسوأ.
جديد في v124 (إصلاح بقاء جدول «مبيعات» فارغًا رغم نجاح الحفظ في البرنامج):
  * كشف أعمدة الترقيم التلقائي (AutoNumber/COUNTER) من مخطط أكسس عبر ODBC،
    واستثناؤها تلقائيًا من INSERT ومن SET في UPDATE — أكسس يرفض إدراج قيمة
    صريحة فيها («الحقل غير قابل للتحديث») فكانت كل سطور الفاتورة تفشل كتابتها
    وتبقى معلقة في المتصفح بلا سبب ظاهر. أكسس نفسه يرقّم السطر تلقائيًا.
  * إصلاح عيب UPDATE في v123: كانت المفاتيح تُقرأ من القاموسات المتحوّلة
    بدل الطلب الأصلي فكانت فارغة دائمًا ويتخطى الجسر كل تحديث بصمت
    (count 0) — عدّلنا رقم الطبخة في مبيعات وغيره لم يكن يصل أكسس أصلًا.
  * عند أي فشل INSERT يُطبع SQL وقيم الصف في نافذة الجسر — تصوير النافذة
    يكفي لتشخيص السبب دون تخمين.
  * v123 بلا أي تغيير آخر (لا إنشاء جداول، لا غير).
جديد في v123 (طلب المستخدم الصريح: «أنا لا أريد إنشاء جدول (ملحق مبيعات)
أنا أريد أخذ بيانات نموذج (معلومات مبيعات) بواسطة الاستعلام من بقية الجداول»):
  1. أُلغي إنشاء «ملحق مبيعات» نهائيًا — الجسر لا يُنشئ أي جدول في قاعدة أكسس
     إطلاقًا (عُكس KNOWN_DDL الخاص بـ v122). بيانات شاشة «معلومات مبيعات»
     يبنيها برنامج HTML بالاستعلام من «مبيعات» + «مشتريات» + «بطاقات المواد»
     فلا حاجة للجدول. إن أُنشئ عندك سابقًا بجسر v122 فأنت حر في حذفه من أكسس
     — البرنامج لن يقرأه ولن يكتب فيه بعد الآن.
  2. تشخيص أوضح لرسالة «جدول غير مسموح» — تُطبع في نافذة الجسر وrepr() كاملًا
     للاسم القادم في الطلب (يُظهر أي رموز/ترميز URL مخفي) حتى يُعرف مصدر أي
     طلب غريب فورًا بدل «%» الغامضة.
  3. صفوف الإدخال التي أُهملت كل أعمدتها تُهمل بدل بناء INSERT () غير صالح
     (بقي من v122)، ورسالة «تاريخ/وقت غير مفهوم» تذكر اسم العمود.
(سجل v122 وما قبله محفوظ أسفل التوثيق الأصلي)
يربط برنامج «Apotheca.html» مباشرة بقاعدة أكسس الأصلية mydb.accdb
بدون أي تحويل: الملف نفسه هو قاعدة البيانات الوحيدة — قراءة وكتابة فورية.

التشغيل:  python جسر_أكسس.py      (أو انقر تشغيل_الجسر.bat)
الإعدادات: ملف إعدادات_الجسر.json بجانب هذا الملف (يُنشأ تلقائيًا):
    db_path    = مسار قاعدة البيانات (الافتراضي C:\\Users\\96393\\Desktop\\Apotheca\\mydb.accdb)
    port       = منفذ الخادم المحلي (الافتراضي 8765)
    read_only  = true لمنع أي كتابة (الافتراضي false)

البرنامج (HTML) يكتشف الجسر تلقائيًا عند فتحه، وفي أول فتح يعرض حوار
«الاتصال بقاعدة البيانات» حيث يمكن للمستخدم اختيار ملف القاعدة بنافذة
أصلية (زر «اختيار قاعدة أخرى…» يستدعي /pick الذي يفتح نافذة اختيار ملف
على هذا الجهاز) — والاختيار يُحفظ في إعدادات_الجسر.json.
إن لم تُختر قاعدة بعد يعمل الجسر رغم ذلك ليصلك حوار الاختيار في البرنامج.
"""
import json
import os
import sys
import threading
import datetime
import queue
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass


def _clean_path(p):
    """v123b: نظّف المسار من محارف التحكّم الخفيّة (Bidi/zero-width/C0/C1) التي
    تتسلّل عند نسخ المسار من سياق RTL فتُكسر مطابقة os.path.exists دون أن يظهر
    الفرق بصريًا — بلاغ «لا يوجد ملف قاعدة البيانات في المسار» رغم ظهوره صحيحًا."""
    if not p:
        return p
    import unicodedata
    return "".join(ch for ch in p if unicodedata.category(ch)[0] != "C").strip()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(BASE_DIR, "إعدادات_الجسر.json")
DEFAULT_DB = r"C:\Users\96393\Desktop\Apotheca\mydb.accdb"
DEFAULT_PORT = 8765

# الجداول المسموح الوصول إليها (حماية من أي وصول عرضي لجداول أخرى)
# 06al: أُضيفا «مبيعات» و«مدفوعات» — نظام فاتورة المبيعات المدمج في فاتورة مشتريات
#       يقرؤهما ويكتب فيهما في نفس قاعدة أكسس هذه عبر نفس الجسر
# 06av: الجدول المسموح الغائب عن القاعدة لا يبقى غائباً — يُعاد فحص مخططه آلياً
#       (عند كل طلب له، وعلى ping كل 15 ثانية) فإذا أُنشئ لاحقاً في أكسس صار متاحاً
#       بلا إعادة تشغيل الجسر — ورسالة الغياب صارت صريحة: «غير موجود في قاعدة
#       البيانات المتصلة» بدل «غير مسموح» الواحدة المضللة (بلاغ المستخدم:
#       «لا دفعات إلى هذا المستودع — جدول غير مسموح: مدفوعات»)
ALLOWED_TABLES = ["مشتريات", "بطاقات المواد", "المستخدم", "مبيعات", "ملحق مبيعات", "مدفوعات", "جديد", "حصص", "مطلوب", "جدول ك صيدلية"]   # 06an + v121: ملحق مبيعات = رأس الفاتورة (يُتجاهل إن غابت من القاعدة)

# v123: أُلغي KNOWN_DDL الخاص بـ v122 نهائيًا — الجسر لا يُنشئ أي جدول في قاعدة
# أكسس إطلاقًا (طلب المستخدم الصريح). الجداول المسموحة الغابة تُرفض برسالة واضحة:
# «الجدول «...» غير موجود في قاعدة البيانات المتصلة» — بلا أي إنشاء.

CFG = {"db_path": DEFAULT_DB, "port": DEFAULT_PORT, "read_only": False}

# طلبات فتح نافذة اختيار الملف — تُنفَّذ في الخيط الرئيسي (متطلب tkinter)
PICK_Q = queue.Queue()
TK_OK = True
try:
    import tkinter  # noqa: F401
except Exception:
    TK_OK = False


def load_cfg():
    global CFG
    try:
        with open(CFG_PATH, "r", encoding="utf-8") as f:
            user = json.load(f)
        for k in CFG:
            if k in user:
                CFG[k] = user[k]
    except Exception:
        pass
    CFG["db_path"] = _clean_path(CFG.get("db_path") or "")   # v123b: نظّف محارف Bidi الخفيّة
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(CFG, f, ensure_ascii=False, indent=2)


def save_cfg():
    try:
        with open(CFG_PATH, "w", encoding="utf-8") as f:
            json.dump(CFG, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ================== طبقة الوصول لقاعدة الأكسس ==================
class Dao:
    """واجهة موحدة فوق pyodbc (ODBC) أو adodbapi (OLE DB) — تُجرّب بالترتيب"""

    # أكسس يخزّن القيم الزمنية «وقتًا فقط» فوق تاريخ أساس 1899-12-30
    ACCESS_EPOCH = datetime.datetime(1899, 12, 30)

    def __init__(self, db_path):
        self.db_path = _clean_path(db_path)   # v123b: نظّف محارف Bidi الخفيّة من المسار
        self.kind = "odbc"
        self.lock = threading.RLock()
        self.conn = None
        self.backend = ""
        self.cols = {}       # table -> {col: odbc_type_code}
        self.auto = {}       # v124: table -> set(أسماء أعمدة الترقيم التلقائي AutoNumber)
        self._auto_noted = set()   # v124: لإطباع تنبيه واحد فقط لكل عمود تلقائي
        self._last_reprobe = 0.0   # 06av: آخر إعادة فحص شاملة للجداول الغائبة (على ping)
        self._ensuring = {}  # v123: عطلٌ وراثي من v122 — لم يعد يُستخدم بعد إلغاء KNOWN_DDL
        # v111: كاش «جدول ك صيدلية الحي» — الاستعلام التجميعي (ثلاث تجميعات + وصلتان في Jet)
        # يستغرق دقائق على القواعد الكبيرة وكان يُرمى عند كل فتح/تحديث ويحمل القفل
        # فتتوقف كل الكتابات والسحب. الآن: نتيجة واحدة كل 60 ثانية + طلب واحد حاسوب
        # (single-flight) + إبطال فوري عند كتابة مبيعات/مشتريات/ك صيدلية.
        self._k_cache = {"at": 0.0, "payload": None}
        self._k_computing = False
        self._k_cond = threading.Condition()
        self._connect()

    def _candidates(self):
        """سلاسل الاتصال الممكنة بالترتيب"""
        p = self.db_path
        return [
            ("pyodbc/ODBC-Access", "odbc",
             "Driver={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=" + p + ";"),
            ("adodbapi/ACE-OLEDB", "ado",
             "Provider=Microsoft.ACE.OLEDB.12.0;Data Source=" + p + ";"),
            ("adodbapi/Jet-OLEDB", "ado",
             "Provider=Microsoft.Jet.OLEDB.4.0;Data Source=" + p + ";"),
        ]

    def _connect(self):
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(
                "لا يوجد ملف قاعدة البيانات في المسار:\n  " + self.db_path +
                "\nاختر الملف الصحيح من زر «اختيار قاعدة أخرى…» في البرنامج")
        errs = []
        for label, kind, cs in self._candidates():
            try:
                if kind == "odbc":
                    import pyodbc  # noqa
                    self.conn = pyodbc.connect(cs, timeout=10)
                else:
                    import adodbapi  # noqa
                    self.conn = adodbapi.connect(cs, timeout=10)
                self.backend = label
                self.kind = kind
                self._read_schema()
                print("✓ اتصل بقاعدة البيانات عبر: " + label)
                self._print_tables()
                return
            except Exception as e:
                errs.append(label + ": " + str(e).split("\n")[0][:160])
        msg = ["✗ تعذر الاتصال بقاعدة الأكسس. التفاصيل:"]
        msg += ["  - " + e for e in errs]
        try:
            import pyodbc
            drv = [d for d in pyodbc.drivers() if "Access" in d or "dBASE" in d]
            msg.append("محركات ODBC المثبتة المتعلقة بأكسس: " +
                       (", ".join(drv) if drv else "لا يوجد إطلاقًا"))
            if not drv:
                msg.append("الحل: ثبّت «Microsoft Access Database Engine 2016 Redistributable» "
                           "بنفس إصدار بايثون (x64 لبايثون 64-bit)، أو ثبّت بايثون 32-bit.")
        except Exception:
            msg.append("ثبّت pyodbc أولاً:  python -m pip install pyodbc")
        raise RuntimeError("\n".join(msg))

    def _read_auto(self, cur, t):
        """v124: كشف أعمدة الترقيم التلقائي (AutoNumber/COUNTER) في جدول عبر ODBC
        catalog API — أكسس يرفض إدراج قيمة صريحة فيها («الحقل غير قابل للتحديث»)
        فتجدر استثناؤها من INSERT وSET مع تركها صالحة في WHERE للبحث والحذف.
        إن لم تدعم السائقة columns() يبقى المجموعة فارغة والسلوك كما كان."""
        try:
            rows = cur.columns(table=t)
            found = set()
            for r in rows:
                tn = str(getattr(r, "type_name", "") or "").upper()
                ai = bool(getattr(r, "is_autoincrement", None))
                if "COUNTER" in tn or "AUTOINCREMENT" in tn or ai:
                    found.add(r.column_name)
            if found:
                self.auto[t] = found
                for c in sorted(found):
                    if (t, c) not in self._auto_noted:
                        self._auto_noted.add((t, c))
                        print("⚠ v124: «" + c + "» في جدول «" + t + "» عمود ترقيم تلقائي — "
                              "الجسر سيتجاهل قيمه المرسلة عند الإدراج/التحديث (أكسس يرقم تلقائيًا)")
        except Exception:
            pass  # بعض المحركات لا تدعم columns() — لا تغيير في السلوك

    def _read_schema(self):
        """قراءة أعمدة الجداول المسموحة وأنواعها من القاعدة نفسها"""
        with self.lock:
            cur = self.conn.cursor()
            for t in ALLOWED_TABLES:
                try:
                    cur.execute("SELECT * FROM [" + t + "] WHERE 1=0")
                    desc = cur.description
                    if desc:
                        self.cols[t] = {d[0]: d[1] for d in desc}
                        self._read_auto(cur, t)   # v124: كشف أعمدة الترقيم التلقائي
                except Exception:
                    pass  # جدول غير موجود — يُستبعد
            cur.close()

    def _print_tables(self):
        """06av: طباعة حالة الجداول المسموحة عند الاتصال — يرى المستخدم فوراً
        هل قاعدته تحوي «مدفوعات» وما إلى ذلك بدل اكتشاف ذلك من رسالة خطأ لاحقة"""
        found = [t for t in ALLOWED_TABLES if t in self.cols]
        missing = [t for t in ALLOWED_TABLES if t not in self.cols]
        print("  الجداول الموجودة في القاعدة: " + ("، ".join("«" + t + "»" for t in found) if found else "لا شيء"))
        if missing:
            print("  جداول غير موجودة (تُفحص آلياً إن أُنشئت لاحقاً): " + "، ".join("«" + t + "»" for t in missing))

    def _reprobe(self, name):
        """06av: إعادة فحص مخطط جدول مسموح غائب عن القاعدة — يغطي الجدول المُنشأ
        بعد تشغيل الجسر أو ملف القاعدة المُستبدل بعد الاتصال (المخطط كان يُقرأ مرة واحدة فقط)"""
        with self.lock:
            try:
                cur = self.conn.cursor()
                cur.execute("SELECT * FROM [" + name + "] WHERE 1=0")
                desc = cur.description
                if desc:
                    self.cols[name] = {d[0]: d[1] for d in desc}
                    self._read_auto(cur, name)   # v124
                cur.close()
            except Exception:
                pass

    def _check(self, name):
        """06av: فصل رسالتَي الخطأ — «غير مسموح» لجدول خارج قائمة الحماية،
        و«غير موجود في قاعدة البيانات المتصلة» لجدول مسموح غائب (كانت الرسالتان
        واحدة: «جدول غير مسموح» حتى لجدول مسموح غير موجود — فأوهمت المستخدم).
        v123: لا إنشاء لأي جدول إطلاقًا (أُلغي KNOWN_DDL بطلب المستخدم)،
        والطلب المرفوض يُطبع في نافذة الجسر بrepr() كاملًا لبيان المصدر."""
        if name not in ALLOWED_TABLES:
            try:
                print("✗ v123: رُفض طلب جدول خارج القائمة المسموحة — الجدول: "
                      + repr(name) + " (طوله " + str(len(name)) + ") — إن لم تكن أنت "
                      "أرسلت هذا الطلب فأبلغ به هذا السطر كما هو")
            except Exception:
                pass
            raise ValueError("جدول غير مسموح: " + repr(name))
        if name not in self.cols:
            self._reprobe(name)   # ربما أُنشئ بعد تشغيل الجسر — فحص أخير قبل الفشل
        if name not in self.cols:
            found = "، ".join("«" + t + "»" for t in ALLOWED_TABLES if t in self.cols)
            raise ValueError("الجدول «" + name + "» غير موجود في قاعدة البيانات المتصلة"
                             + (" — الجداول الموجودة: " + found if found else " — القاعدة بلا جداول من القائمة"))

    # ---------- أنواع البيانات ----------
    # كودات النوع تختلف بين pyodbc (ODBC) وadodbapi (ADO) — وأحيانًا يُرجع النوع كنوع بايثون
    ODBC_NUM = (2, 3, 4, 5, 8, 16, 17, 18, 19, 20, 21, -5, -6, -7)   # SQL_REAL=7 رقمي أيضًا
    ODBC_DATE = (9, 10, 11, 91, 92, 93)
    ADO_NUM = (2, 3, 4, 5, 6, 14, 16, 17, 18, 19, 20, 21, 131, 139)
    ADO_DATE = (7, 135)

    def _is_num(self, t):
        if isinstance(t, type):
            return t in (int, float)
        try:
            return int(t) in (self.ODBC_NUM if self.kind == "odbc" else self.ADO_NUM)
        except Exception:
            return False

    def _is_date(self, t):
        if isinstance(t, type):
            return t is datetime.datetime or t is datetime.date
        try:
            return int(t) in (self.ODBC_DATE if self.kind == "odbc" else self.ADO_DATE)
        except Exception:
            return False

    @staticmethod
    def _norm_digits(s):
        """تحويل الأرقام العربية-الهندية ٠-٩ / ۰-۹ إلى لاتينية قبل التحليل"""
        return str(s).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹",
                                              "01234567890123456789"))

    def _conv_in(self, col, t, v):
        """قيمة قادمة من البرنامج → قيمة تُكتب في أكسس"""
        if v is None or v == "":
            return None
        if self._is_num(t):
            s = self._norm_digits(v).replace("،", "").replace(",", "").strip()
            f = float(s)
            return int(f) if f == int(f) and t in (2, 4, 5, 16, 17, 18, 19, 20, 21, -5, -6) else f
        if self._is_date(t):
            s = self._norm_digits(v).strip()
            if not s:
                return None
            # وقت فقط؟ (12/24 ساعة، مع ص/م أو AM/PM — تدعم الصيغ العربية)
            tstr = s
            for ar, en in (("صباحًا", "AM"), ("صباحا", "AM"), ("ص", "AM"),
                           ("مساءً", "PM"), ("مساء", "PM"), ("م", "PM")):
                if tstr.endswith(ar):
                    tstr = tstr[:-len(ar)].strip() + " " + en
                    break
            for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p"):
                try:
                    d = datetime.datetime.strptime(tstr, fmt)
                    return self.ACCESS_EPOCH + datetime.timedelta(
                        hours=d.hour, minutes=d.minute, seconds=d.second)
                except ValueError:
                    pass
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
                        "%Y-%m-%dT%H:%M:%S", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d",
                        "%d/%m/%Y %H:%M:%S", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
                try:
                    return datetime.datetime.strptime(s, fmt)
                except ValueError:
                    pass
            raise ValueError("العمود «" + str(col) + "»: تاريخ/وقت غير مفهوم: " + s)
        return str(v)

    @staticmethod
    def _conv_out(v):
        """قيمة قادمة من أكسس → قيمة JSON للبرنامج"""
        if isinstance(v, datetime.datetime):
            if v.date() == Dao.ACCESS_EPOCH.date():   # «وقت فقط» بصيغة أكسس الداخلية
                return v.strftime("%H:%M:%S")
            if v.hour or v.minute or v.second:
                return v.strftime("%Y-%m-%d %H:%M:%S")
            return v.strftime("%Y-%m-%d")
        if isinstance(v, datetime.time):              # بعض المحركات تُرجع وقتًا صريحًا
            return v.strftime("%H:%M:%S")
        if isinstance(v, datetime.date):
            return v.strftime("%Y-%m-%d")
        return v

    # ---------- العمليات ----------
    def ping(self):
        with self.lock:
            # 06av: كل 15 ثانية كحد أقصى — أعِد فحص الجداول المسموحة الغائبة
            # فتصير متاحة تلقائياً إن أُنشئت في أكسس أثناء عمل الجسر (وحدثّ قائمة ping)
            now = time.time()
            if now - self._last_reprobe > 15:
                self._last_reprobe = now
                for t in ALLOWED_TABLES:
                    if t not in self.cols:
                        self._reprobe(t)
            return {"ok": True, "connected": True, "db": self.db_path,
                    "backend": self.backend,
                    "read_only": bool(CFG.get("read_only")),
                    "tables": [t for t in ALLOWED_TABLES if t in self.cols]}

    def table(self, name, refresh=False):
        self._check(name)   # 06av: فصل «غير مسموح» عن «غير موجود» + إعادة الفحص
        if name == "جدول ك صيدلية":
            return self.table_k_pharmacy(refresh=refresh)
        with self.lock:
            cur = self.conn.cursor()
            cur.execute("SELECT * FROM [" + name + "]")
            names = [d[0] for d in cur.description]
            rows = [dict(zip(names, (self._conv_out(v) for v in row)))
                    for row in cur.fetchall()]
            cur.close()
        return {"ok": True, "cols": names, "rows": rows}

    # 06ay: «جدول ك صيدلية» حيًا — طلب المستخدم: فتح فاتورة المبيعات يسحب هذا الجدول وحده.
    # نفس استعلام6 الحرفي من Modul كامل (SELECT بلا INTO، والنقاط بدل البانج لصيغة ADO):
    # ك صيدلية = ك مشتريات − ك مبيعات لكل (مادة، طبخة، تكلفة، صنع، صلاحية) + بطاقات المواد،
    # باستبعاد الرصيد ≤ 0.001. القراءة حية من مشتريات/مبيعات فتحمل فواتير المتصفح
    # المكتوبة عبر الجسر فورًا، بخلاف الجدول الثابت الذي يُبنى عند الحفظ من نموذج أكسس فقط.
    _KSQL_LIVE = (
        "SELECT q.[المادة], b.[الشركة], q.[التكلفة], b.[عموم معتمد] AS [عموم], "
        "q.[ك صيدلية], q.[رقم الطبخة], q.[تاريخ الصنع], q.[تاريخ انتهاء الفعالية], "
        "b.[رمز الباركود], q.[ك مشتريات], q.[ك مبيعات], b.[التصنيف], "
        "b.[التركيب الكيميائي], b.[الرمز], b.[السعر الأساسي] "
        "FROM ( "
        "SELECT p.[المادة], "
        "(p.[ك مشتريات] - IIf(IsNull(s.[ك مبيعات]), 0, s.[ك مبيعات])) AS [ك صيدلية], "
        "p.[ك مشتريات], s.[ك مبيعات], p.[التكلفة], p.[رقم الطبخة], "
        "p.[تاريخ الصنع], p.[تاريخ انتهاء الفعالية] "
        "FROM ( "
        "SELECT c.[المادة], Sum(c.[الكمية] + c.[المجاني]) AS [ك مشتريات], "
        "(c.[سعر الشراء]*c.[الكمية]/(c.[الكمية]+c.[المجاني]))"
        "-((c.[سعر الشراء]*c.[الكمية]/(c.[الكمية]+c.[المجاني]))*c.[حسم %]/100) AS [التكلفة], "
        "c.[رقم الطبخة], c.[تاريخ الصنع], c.[تاريخ انتهاء الفعا] AS [تاريخ انتهاء الفعالية] "
        "FROM [مشتريات] AS c "
        "GROUP BY c.[المادة], "
        "(c.[سعر الشراء]*c.[الكمية]/(c.[الكمية]+c.[المجاني]))"
        "-((c.[سعر الشراء]*c.[الكمية]/(c.[الكمية]+c.[المجاني]))*c.[حسم %]/100), "
        "c.[رقم الطبخة], c.[تاريخ الصنع], c.[تاريخ انتهاء الفعا] "
        ") AS p "
        "LEFT JOIN ( "
        "SELECT s0.[المادة], Sum(s0.[الكمية]) AS [ك مبيعات], s0.[رقم الطبخة] "
        "FROM [مبيعات] AS s0 "
        "GROUP BY s0.[المادة], s0.[رقم الطبخة] "
        ") AS s ON (p.[رقم الطبخة] = s.[رقم الطبخة]) AND (p.[المادة] = s.[المادة]) "
        "ORDER BY p.[المادة] "
        ") AS q "
        "INNER JOIN [بطاقات المواد] AS b ON q.[المادة] = b.[المادة] "
        "WHERE ((q.[ك صيدلية]) <> 0 AND (q.[ك صيدلية]) > 0.001) "
        "ORDER BY q.[المادة], b.[الشركة]"
    )

    K_CACHE_TTL = 60.0   # v111: ثواني صلاحية كاش «ك صيدلية الحي»

    def _invalidate_k(self, name):
        if name in ("مبيعات", "مشتريات", "جدول ك صيدلية"):
            with self._k_cond:
                self._k_cache.update({"at": 0.0, "payload": None})
                self._k_cond.notify_all()

    def _tx_clean(self):
        """v125: تأكد أن المعاملة نظيفة قبل بدء دفعة كتابة — أي صفوف منفذة معلّقة
        من فشل سابق (لم تُلغَ حينها) تُراجع هنا كي لا تُسقط بصمت داخل commit()
        لهذه الدفعة أو أي كتابة لاحقة. الاستدعاء محاط بtry لأن بعض المحركات
        ترفض rollback بلا معاملة مفتوحة — وحينها لا شيء يُلغى أصلًا."""
        try:
            self.conn.rollback()
        except Exception:
            pass

    def table_k_pharmacy(self, refresh=False):
        """v111: كاش + طلب حاسوب واحد — الاستعلام الثقيل يُنفَّذ مرة كل 60 ثانية
        مهما تعددت الطلبات، والبقية تنتظر النتيجة الجاهزة بدل تراكمها خلف القفل."""
        import time as _time
        if not refresh:
            with self._k_cond:
                if self._k_cache["payload"] and                         _time.time() - self._k_cache["at"] < self.K_CACHE_TTL:
                    return self._k_cache["payload"]
        self._compute_k_pharmacy()
        with self._k_cond:
            if self._k_cache["payload"]:
                return self._k_cache["payload"]
        # بديل: الجدول الثابت كما هو (قد يكون قديمًا — يُبنى عند الحفظ من أكسس فقط)
        try:
            with self.lock:
                cur = self.conn.cursor()
                cur.execute("SELECT * FROM [جدول ك صيدلية]")
                names = [d[0] for d in cur.description]
                rows = [dict(zip(names, (self._conv_out(v) for v in row)))
                        for row in cur.fetchall()]
                cur.close()
            return {"ok": True, "cols": names, "rows": rows, "live": False}
        except Exception as e:
            return {"ok": False, "error": str(e)[:300]}

    def _compute_k_pharmacy(self):
        # طلب واحد حاسوب: من بدأ الحساب يكمل والبقية تنتظر الإشارة
        with self._k_cond:
            if self._k_computing:
                self._k_cond.wait(timeout=120)
                return
            self._k_computing = True
        try:
            with self.lock:
                cur = self.conn.cursor()
                cur.execute(self._KSQL_LIVE)
                names = [d[0] for d in cur.description]
                rows = [dict(zip(names, (self._conv_out(v) for v in row)))
                        for row in cur.fetchall()]
                cur.close()
            payload = {"ok": True, "cols": names, "rows": rows, "live": True}
            with self._k_cond:
                self._k_cache.update({"at": __import__("time").time(), "payload": payload})
                self._k_cond.notify_all()
        except Exception:
            with self._k_cond:
                self._k_cond.notify_all()
        finally:
            with self._k_cond:
                self._k_computing = False
                self._k_cond.notify_all()


    def _validate(self, name, data):
        if CFG.get("read_only"):
            # v122: فحص القراءة فقط أولاً — رسالة منع الكتابة تسبق رسالة غياب الجدول
            # (وإلا ظهرت «الجدول غير موجود» لجدول لن يُنشأ أصلًا في القراءة فقط)
            raise PermissionError("القاعدة مفتوحة بوضع القراءة فقط (إعدادات_الجسر.json)")
        self._check(name)   # 06av: فصل «غير مسموح» عن «غير موجود» + إعادة الفحص
        types = self.cols[name]
        out = []
        for d in data:
            o = {}
            for k, v in d.items():
                if k not in types:
                    continue  # تجاهل الأعمدة غير الموجودة في الجدول فعليًا (شهر/سنة المشتقة)
                o[k] = self._conv_in(k, types[k], v)
            out.append(o)
        return out

    def insert(self, name, rows):
        rows = self._validate(name, rows)
        # v124: أسقط أعمدة الترقيم التلقائي قبل البناء — أكسس يرفض INSERT بقيمة صريحة
        # في عمود AutoNumber («الحقل غير قابل للتحديث») فيبقى الصف معلقًا في البرنامج
        # للأبد ويبدو الحفظ ناجحًا محليًا بينما جدول مبيعات يبقى فارغًا. أكسس نفسه
        # يرقّم السطر، وقيمته المرسلة (من sqlite المحلي) تُهمل ببساطة.
        auto = self.auto.get(name) or set()
        if auto:
            for r in rows:
                for c in auto:
                    r.pop(c, None)
        rows = [r for r in rows if r]   # v122: صف أُهملت كل أعمدته (غير موجودة في الجدول) يُهمل بدل INSERT () المعطوب
        if not rows:
            return {"ok": True, "count": 0}
        with self.lock:
            self._tx_clean()   # v125: نظّف أي معاملة متروكة قبل الدفعة
            cur = self.conn.cursor()
            cols = list(rows[0].keys())
            sql = ("INSERT INTO [" + name + "] (" +
                   ",".join("[" + c + "]" for c in cols) + ") VALUES (" +
                   ",".join("?" * len(cols)) + ")")
            n = 0
            for i, r in enumerate(rows):
                try:
                    cur.execute(sql, [r.get(c) for c in cols])
                except Exception as e:
                    # v125: ألغِ المعاملة كاملة — الصفوف المنفذة قبل الفشل لا تُكتب،
                    # وإعادة إرسال المجموعة من طابور البرنامج لا تكرر شيئًا (كل شيء أو لا شيء)
                    try:
                        self.conn.rollback()
                    except Exception:
                        pass
                    # v124: اطبع SQL وقيم الصف في نافذة الجسر قبل رفع الخطأ —
                    # تصوير النافذة يكفي لتشخيص أي رفض من أكسس دون تخمين
                    print("✗ v125: فشل INSERT في «" + name + "» — الصف " + str(i + 1) + " من " + str(len(rows)) + " — أُلغيت المعاملة كلها: لم يُكتب أي صف في أكسس")
                    print("   SQL: " + sql)
                    print("   قيم الصف: " + repr({c: r.get(c) for c in cols})[:400])
                    try:
                        cur.close()
                    except Exception:
                        pass
                    raise RuntimeError("فشل إدراج الصف " + str(i + 1) + " من " + str(len(rows)) + " في «" + name + "»: " + str(e).split("\n")[0][:200] + " — لم يُكتب أي صف (أُلغيت المعاملة) وسيُعاد إرسال المجموعة كاملة")
                n += 1
            self.conn.commit()
            cur.close()
        self._invalidate_k(name)   # v111: كاش ك صيدلية يُبطل فورًا عند الكتابة
        return {"ok": True, "count": n}

    def update(self, name, items):
        # v124: بُنيت keys قبل إعادة ربط items — في v123 كان السطر الثاني يقرأ
        # it.get("keys") من القاموسات المتحوّلة (قاموسات SET) لا من الطلب الأصلي
        # فكان keys فارغًا دائمًا ويُتخطى كل UPDATE بصمت (count 0).
        keys = [self._validate(name, [it.get("keys", {})])[0] for it in items]
        items = self._validate(name, [it.get("set", {}) for it in items])
        auto = self.auto.get(name) or set()   # v124
        n = 0
        with self.lock:
            self._tx_clean()   # v125
            cur = self.conn.cursor()
            ki = 0
            for kr, sr in zip(keys, items):
                ki += 1
                if auto:   # v124: الترقيم التلقائي يُقبل في WHERE ويُرفض في SET
                    for c in auto:
                        sr.pop(c, None)
                if not sr or not kr:
                    continue
                sets = ",".join("[" + c + "]=?" for c in sr)
                whs = " AND ".join("([" + c + "]=? OR ([" + c + "] IS NULL AND ? IS NULL))" for c in kr)
                try:
                    cur.execute("UPDATE [" + name + "] SET " + sets + " WHERE " + whs,
                                list(sr.values()) + list(kr.values()) + list(kr.values()))
                except Exception as e:
                    try:
                        self.conn.rollback()
                    except Exception:
                        pass
                    print("✗ v125: فشل UPDATE في «" + name + "» — العنصر " + str(ki) + " من " + str(len(items)) + " — أُلغيت المعاملة كلها: لم يُكتب أي تحديث في أكسس")
                    try:
                        cur.close()
                    except Exception:
                        pass
                    raise RuntimeError("فشل تحديث العنصر " + str(ki) + " من " + str(len(items)) + " في «" + name + "»: " + str(e).split("\n")[0][:200] + " — لم يُكتب أي تحديث (أُلغيت المعاملة) وسيُعاد إرسال المجموعة كاملة")
                n += cur.rowcount if cur.rowcount > 0 else 0
            self.conn.commit()
            cur.close()
        self._invalidate_k(name)   # v111
        return {"ok": True, "count": n}

    def delete(self, name, rows):
        rows = self._validate(name, rows)
        n = 0
        with self.lock:
            self._tx_clean()   # v125
            cur = self.conn.cursor()
            di = 0
            for kr in rows:
                di += 1
                if not kr:
                    continue
                whs = " AND ".join("([" + c + "]=? OR ([" + c + "] IS NULL AND ? IS NULL))" for c in kr)
                try:
                    cur.execute("DELETE FROM [" + name + "] WHERE " + whs,
                                list(kr.values()) + list(kr.values()))
                except Exception as e:
                    try:
                        self.conn.rollback()
                    except Exception:
                        pass
                    print("✗ v125: فشل DELETE في «" + name + "» — العنصر " + str(di) + " من " + str(len(rows)) + " — أُلغيت المعاملة كلها: لم يُحذف شيء في أكسس")
                    try:
                        cur.close()
                    except Exception:
                        pass
                    raise RuntimeError("فشل حذف العنصر " + str(di) + " من " + str(len(rows)) + " في «" + name + "»: " + str(e).split("\n")[0][:200] + " — لم يُحذف شيء (أُلغيت المعاملة) وسيُعاد إرسال المجموعة كاملة")
                n += max(cur.rowcount, 0)
            self.conn.commit()
            cur.close()
        self._invalidate_k(name)   # v111
        return {"ok": True, "count": n}


DAO = None          # يبقى None حتى ينجح الاتصال — يمكن اختيار القاعدة من البرنامج


def connect_dao(path):
    """اتصال جديد بمسار قاعدة — يُستخدم عند الإقلاع وعند اختيار ملف من البرنامج"""
    global DAO
    d = Dao(path)
    DAO = d
    return d


# ================== نافذة اختيار الملف الأصلية (tkinter في الخيط الرئيسي) ==================
def pick_loop():
    """حلقة الخيط الرئيسي: تفتح نافذة اختيار ملف أكسس عند طلب /pick"""
    while True:
        req = PICK_Q.get()
        if req is None:
            break
        ev, out = req
        path, err = None, None
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            try:
                root.attributes("-topmost", True)
            except Exception:
                pass
            initdir = ""
            try:
                d = os.path.dirname(CFG.get("db_path") or "")
                if os.path.isdir(d):
                    initdir = d
            except Exception:
                pass
            path = filedialog.askopenfilename(
                title="اختر ملف قاعدة بيانات أكسس",
                initialdir=initdir,
                filetypes=[("قواعد بيانات أكسس", "*.accdb *.mdb"),
                           ("كل الملفات", "*.*")])
            root.destroy()
        except Exception as e:
            err = str(e)
        out["path"] = path
        out["err"] = err
        ev.set()


# ================== خادم HTTP المحلي ==================
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        # v111: gzip للردود الكبيرة — سحب الجداول عبر الشبكة يتقلص 3-5 أضعاف
        if len(body) > 4096 and "gzip" in (self.headers.get("Accept-Encoding") or ""):
            import gzip as _gzip
            comp = _gzip.compress(body, 5)
            if len(comp) < len(body):
                body = comp
                self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

    def do_GET(self):
        p = self.path.split("?")[0]
        try:
            if p in ("/", "/ping"):
                if DAO is not None:
                    self._send(DAO.ping())
                else:
                    self._send({"ok": True, "connected": False, "db": CFG.get("db_path", ""),
                                "backend": "", "read_only": bool(CFG.get("read_only")),
                                "tables": []})
            elif p == "/whoami":   # v208: اسم مستخدم ويندوز واسم الجهاز لخانة «user from : HOST» (كانت 404 منذ v169 والبرنامج يطلبها كل 5 ثوان)
                import os as _os, getpass as _gp
                try:
                    u = _os.environ.get("USERNAME") or _os.environ.get("USER") or _gp.getuser()
                except Exception:
                    u = ""
                h = _os.environ.get("COMPUTERNAME") or _os.environ.get("HOSTNAME") or ""
                self._send({"ok": True, "user": u, "host": h})
            elif p == "/pick":
                self._pick()
            elif p.startswith("/api/table/"):
                if DAO is None:
                    raise ValueError("لم يتم اختيار قاعدة البيانات بعد — استخدم زر اختيار القاعدة في البرنامج")
                from urllib.parse import unquote, parse_qs
                q = parse_qs(self.path.split("?", 1)[1]) if "?" in self.path else {}
                force = q.get("refresh", ["0"])[0] in ("1", "true")
                seg = p[len("/api/table/"):]
                name = unquote(seg)
                # v123c: طباعة تشخيصيّة — تُظهر self.path الخام وseg وname بعد unquote،
                # لكشف أيّ اقتطاع/إعادة كتابة في طبقة HTTP قبل وصول الطلب إلى _check
                print("[table] self.path=" + repr(self.path) + "  len=" + str(len(self.path))
                      + "  seg=" + repr(seg) + "  name=" + repr(name) + "  name_len=" + str(len(name)))
                self._send(DAO.table(name, refresh=force))
            else:
                self._send({"ok": False, "error": "مسار غير معروف"}, 404)
        except Exception as e:
            print("✗ خطأ GET " + p + ": " + str(e)[:300])
            self._send({"ok": False, "error": str(e)[:300]}, 500)

    def _pick(self):
        """يفتح نافذة اختيار ملف القاعدة على هذا الجهاز ويعيد المسار"""
        if not TK_OK:
            self._send({"ok": False,
                        "error": "نافذة الاختيار غير متاحة (tkinter غير مثبت) — "
                                 "اكتب المسار يدويًا في ملف إعدادات_الجسر.json"}, 500)
            return
        ev = threading.Event()
        out = {}
        PICK_Q.put((ev, out))
        if not ev.wait(300):   # 5 دقائق كحد أقصى لاختيار الملف
            self._send({"ok": False, "error": "انتهت مهلة اختيار الملف"}, 500)
            return
        if out.get("err"):
            self._send({"ok": False, "error": str(out["err"])[:300]}, 500)
            return
        if not out.get("path"):
            self._send({"ok": True, "canceled": True})
            return
        self._send({"ok": True, "path": out["path"]})

    def do_POST(self):
        p = self.path.split("?")[0]
        try:
            ln = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(ln).decode("utf-8") or "{}")
            if p == "/api/config":
                self._config(body)
                return
            parts = [x for x in p.split("/") if x]  # api/<table>/<op>
            if len(parts) != 3:
                raise ValueError("مسار غير صحيح")
            _, t, op = parts
            from urllib.parse import unquote
            t = unquote(t)
            if DAO is None:
                raise ValueError("لم يتم اختيار قاعدة البيانات بعد — استخدم زر اختيار القاعدة في البرنامج")
            if op == "insert":
                self._send(DAO.insert(t, body.get("rows", [])))
            elif op == "update":
                self._send(DAO.update(t, body.get("rows", [])))
            elif op == "delete":
                self._send(DAO.delete(t, body.get("rows", [])))
            else:
                self._send({"ok": False, "error": "عملية غير معروفة"}, 404)
        except Exception as e:
            print("✗ خطأ POST " + p + ": " + str(e)[:300])
            self._send({"ok": False, "error": str(e)[:300]}, 500)

    def _config(self, body):
        """اختيار قاعدة من البرنامج: db_path (إلزامي) + read_only (اختياري)"""
        global CFG
        p = _clean_path(str(body.get("db_path") or "").strip().strip('"'))   # v123b: نظّف محارف Bidi
        if not p:
            raise ValueError("لم يُرسل مسار قاعدة البيانات")
        if not os.path.exists(p):
            raise ValueError("الملف غير موجود: " + p)
        ro = bool(body.get("read_only", CFG.get("read_only") or False))
        connect_dao(p)          # يرمي خطأ واضحًا إن فشل الاتصال — يصل الحوار في البرنامج
        CFG["db_path"] = p
        CFG["read_only"] = ro
        save_cfg()
        print("✓ تغيّرت قاعدة البيانات من البرنامج إلى: " + p)
        self._send(DAO.ping())


def main():
    load_cfg()
    print("=" * 56)
    print("   جسر قاعدة البيانات — Apotheca (أكسس بدون تحويل) — v125 (ذرية الكتابة: rollback عند أي فشل)")
    print("=" * 56)
    print("القاعدة: " + CFG["db_path"])
    try:
        connect_dao(CFG["db_path"])
    except Exception as e:
        print(str(e))
        print("الجسر سيعمل رغم ذلك — اختر ملف القاعدة من داخل البرنامج")
        print("(حوار «الاتصال بقاعدة البيانات» عند أول فتح، أو من الإعدادات).")
    port = int(CFG.get("port") or DEFAULT_PORT)
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print("الجسر يعمل الآن: http://127.0.0.1:%d" % port)
    print("افتح «Apotheca.html» كالمعتاد — سيكتشف الجسر تلقائيًا.")
    print("(اترك هذه النافذة مفتوحة أثناء العمل — إغلاقها يفصل البرنامج عن القاعدة)")
    try:
        pick_loop()   # الخيط الرئيسي حصريًا لنوافذ اختيار الملف
    except KeyboardInterrupt:
        print("\nأُغلق الجسر.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
