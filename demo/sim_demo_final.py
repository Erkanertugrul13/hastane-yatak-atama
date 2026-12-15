import math
import numpy as np
import pandas as pd
import simpy
from ortools.sat.python import cp_model

SERVIS_SAYISI = 2
YATAK_PER_SERVIS = 15
ORT_YATIS = 5.89          # gün
ISINMA = 30.0             # gün
OLCUM = 180.0             # gün
SAAT = 24
MIN_SURE_SAAT = 12
GECIKME_PAYI_SAAT = 6
KALAN_SURE_MODU = "temkinli"
MAKS_ADAY = 15
COZUCU_SURE = 0.5
DET_SURE = 0.25
GUVENLIK_SN = 60.0
UZUN_YATIS = 7.0
AGIRLIK = {3: 3, 2: 2, 1: 1}
RISK_ALFA = 0.0
YUKSEK_RISK = 71
_RISK = pd.read_csv("tani_riski_tablosu_v2.csv").set_index("kod").tani_riski.to_dict()


_TAB = pd.read_csv("tani_riski_tablosu_v2.csv").set_index("kod")
_OLUM, _HASAR = _TAB.olum.to_dict(), _TAB.hasar.to_dict()
SINIR = None


def ref_sinir(tani):
    o, hz = _OLUM.get(tani, 3), _HASAR.get(tani, 3)
    return 2.0 if o >= 9 else (7.0 if (o >= 7 or hz >= 8) else math.inf)


def hasta_siniri(tani):
    if isinstance(SINIR, tuple):
        return float(SINIR[1])
    r = ref_sinir(tani)
    if SINIR is None or r == math.inf: return math.inf
    return r if SINIR == "kademeli" else float(SINIR)


def _gec(h):
    a = h.get("asim")
    return (0, -a) if a is not None else (1, 0)


RISK_FORMUL = 10
_RISK5 = (5 * _TAB.olum + _TAB.hasar).to_dict()


def risk_agirligi(h):
    oran = h["risk5"] / 60 if RISK_FORMUL == 5 else h["risk"] / 110
    return int(round(100 * AGIRLIK[h["oncelik"]] * (1 + RISK_ALFA * oran)))

TAHMIN_SUTUNU = {
    "medyan": "medyan_referans",
    "lr": "dogrusal_regresyon",
    "rf": "rastgele_orman",
    "gb": "gradyan_artirma",
    "q90": "kantil_90",
    "gercek": "los",
}


# hasta akışı
def hasta_akisi(havuz, yogunluk, tohum, bitis=400.0):
    rng = np.random.default_rng(tohum)
    lam = yogunluk * SERVIS_SAYISI * YATAK_PER_SERVIS / ORT_YATIS
    n = int(lam * bitis * 1.3) + 50
    gelis = np.cumsum(rng.exponential(1 / lam, n))
    gelis = gelis[gelis < bitis]
    idx = rng.integers(0, len(havuz), len(gelis))
    secim = havuz.iloc[idx].reset_index(drop=True)
    secim["gelis"] = gelis
    secim["servis"] = rng.integers(0, SERVIS_SAYISI, len(gelis))
    secim["tani"] = secim["CCSR Diagnosis Code"].astype(str)
    secim["id"] = np.arange(len(gelis))
    return secim


# yerleştirme kuralları
def _oncelik_sirasi(bekleyen):
    return sorted(bekleyen, key=lambda h: (-h["oncelik"], _gec(h), h["gelis"]))


def politika_fcfs(t, servis, bos, bekleyen, dolu, rng):
    return _oncelik_sirasi(bekleyen)[:len(bos)]


def politika_onceliksiz(t, servis, bos, bekleyen, dolu, rng):
    return sorted(bekleyen, key=lambda h: h["gelis"])[:len(bos)]


def politika_rastgele(t, servis, bos, bekleyen, dolu, rng):
    sira = list(bekleyen); rng.shuffle(sira)
    return sira[:len(bos)]


def politika_kisa_once(t, servis, bos, bekleyen, dolu, rng):
    return sorted(bekleyen, key=lambda h: (-h["oncelik"], h["tahmin"], h["gelis"]))[:len(bos)]


_KALAN = None
def kalan_omur(gecen_gun):
    global _KALAN
    if _KALAN is None:
        d = pd.read_parquet("analiz_verisi.parquet", columns=["los", "kume"])
        los = np.sort(d.loc[d.kume == "egitim", "los"].to_numpy().astype(float))
        _KALAN = np.array([los[los > x].mean() - x if (los > x).any() else 1.0 for x in range(121)])
    return float(_KALAN[min(int(gecen_gun), 120)])


_TANI_KALAN = None
def kalan_tani(tani, gecen_gun, m=50):
    global _TANI_KALAN
    if _TANI_KALAN is None:
        d = pd.read_parquet("analiz_verisi.parquet", columns=["los", "kume", "CCSR Diagnosis Code"])
        d = d[d.kume == "egitim"]
        X = np.arange(121)
        def tablo(los):
            los = np.sort(los.astype(float)); n = len(los) - np.searchsorted(los, X, side="right")
            top = np.array([los[los > x].sum() for x in X]) - n * X
            return n, np.where(n > 0, top / np.maximum(n, 1), 1.0)
        gn, gk = tablo(d.los.values)
        kat = {}
        for k, g in d.groupby(d["CCSR Diagnosis Code"].str[:3]):
            n, v = tablo(g.los.values); kat[k] = (n * v + m * gk) / (n + m)
        tan = {}
        for k, g in d.groupby("CCSR Diagnosis Code"):
            n, v = tablo(g.los.values); ust = kat.get(k[:3], gk); tan[k] = (n * v + m * ust) / (n + m)
        _TANI_KALAN = (gk, kat, tan)
    gk, kat, tan = _TANI_KALAN
    dizi = tan.get(tani, kat.get(str(tani)[:3], gk))
    return float(dizi[min(int(gecen_gun), 120)])


def cpsat_plan(t, bos_sayisi, dolu_bitis, bekleyen, sure_siniri=COZUCU_SURE):
    adaylar = bekleyen[:MAKS_ADAY]
    T = int(round(t * SAAT))
    yataklar = [T] * bos_sayisi
    for bitis, baslangic, tani in dolu_bitis:
        if KALAN_SURE_MODU in ("tani", "tani_max"):
            kalan = kalan_tani(tani, t - baslangic)
            if KALAN_SURE_MODU == "tani_max": kalan = max(kalan, bitis - t)
            yataklar.append(T + max(GECIKME_PAYI_SAAT, int(round(kalan * SAAT))))
        elif KALAN_SURE_MODU == "temkinli":
            kalan = max(bitis - t, kalan_omur(t - baslangic))
            yataklar.append(T + max(GECIKME_PAYI_SAAT, int(round(kalan * SAAT))))
        elif bitis > t:
            yataklar.append(max(int(round(bitis * SAAT)), T + 1))
        elif KALAN_SURE_MODU == "kalan_omur":
            yataklar.append(T + max(GECIKME_PAYI_SAAT, int(round(kalan_omur(t - baslangic) * SAAT))))
        else:
            yataklar.append(T + GECIKME_PAYI_SAAT)
    sure = [max(MIN_SURE_SAAT, int(round(h["tahmin"] * SAAT))) for h in adaylar]
    ufuk = max(yataklar) + sum(sure) + 1

    m = cp_model.CpModel()
    s = [m.NewIntVar(T, ufuk, f"s{i}") for i in range(len(adaylar))]
    x = [[m.NewBoolVar(f"x{i}_{b}") for b in range(len(yataklar))] for i in range(len(adaylar))]
    for b, serbest in enumerate(yataklar):
        araliklar = []
        if serbest > T:
            araliklar.append(m.NewIntervalVar(T, serbest - T, serbest, f"dolu{b}"))
        for i in range(len(adaylar)):
            araliklar.append(m.NewOptionalFixedSizeIntervalVar(s[i], sure[i], x[i][b], f"a{i}_{b}"))
        m.AddNoOverlap(araliklar)
    for i in range(len(adaylar)):
        m.AddExactlyOne(x[i])                               # her hasta tek yatak
    # öncelik kuralı
    for i in range(len(adaylar)):
        for j in range(len(adaylar)):
            if adaylar[i]["oncelik"] > adaylar[j]["oncelik"]:
                m.Add(s[i] <= s[j])
            elif adaylar[i]["oncelik"] == adaylar[j]["oncelik"] and _gec(adaylar[i]) < _gec(adaylar[j]):
                m.Add(s[i] <= s[j])
            elif (adaylar[i]["oncelik"] == adaylar[j]["oncelik"] and sure[i] == sure[j] and adaylar[i]["risk"] == adaylar[j]["risk"] and _gec(adaylar[i]) == _gec(adaylar[j])
                  and adaylar[i]["gelis"] < adaylar[j]["gelis"]):
                m.Add(s[i] <= s[j])
    # boş yatak varsa hasta bekletilmez
    simdi = []
    for i in range(len(adaylar)):
        z = m.NewBoolVar(f"simdi{i}")
        m.Add(s[i] == T).OnlyEnforceIf(z)
        m.Add(s[i] > T).OnlyEnforceIf(z.Not())
        simdi.append(z)
    m.Add(sum(simdi) == min(bos_sayisi, len(adaylar)))
    kisa = sorted(range(len(adaylar)), key=lambda i: (-adaylar[i]["oncelik"], _gec(adaylar[i]), sure[i] / risk_agirligi(adaylar[i]), adaylar[i]["gelis"]))
    for k, i in enumerate(kisa):
        m.AddHint(simdi[i], 1 if k < min(bos_sayisi, len(adaylar)) else 0)
    # amaç: ağırlıklı toplam bekleme
    birincil = sum(risk_agirligi(h) * s[i] for i, h in enumerate(adaylar))
    ikincil = sum(int(math.ceil(sure[i] / SAAT)) * simdi[i] for i in range(len(adaylar)))
    M = sum(int(math.ceil(d / SAAT)) for d in sure) + 1
    m.Minimize(M * birincil + ikincil)

    c = cp_model.CpSolver()
    c.parameters.max_deterministic_time = DET_SURE
    c.parameters.max_time_in_seconds = GUVENLIK_SN
    c.parameters.num_workers = 1
    c.parameters.random_seed = 1
    durum = c.Solve(m)
    if durum not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, None, c.StatusName(durum)
    secilen = [h for i, h in enumerate(adaylar) if c.Value(s[i]) == T]
    plan = [c.Value(s[i]) / SAAT for i in range(len(adaylar))]
    return secilen, plan, c.StatusName(durum)


def politika_risk_once(t, servis, bos, bekleyen, dolu, rng):
    return sorted(bekleyen, key=lambda h: (-h["oncelik"], -h["risk"], h["gelis"]))[:len(bos)]


def politika_kisa_once_risk(t, servis, bos, bekleyen, dolu, rng):
    return sorted(bekleyen, key=lambda h: (-h["oncelik"], _gec(h), h["tahmin"] / risk_agirligi(h), h["gelis"]))[:len(bos)]


def politika_cpsat(t, servis, bos, bekleyen, dolu, rng, sayac=None):
    sirali = _oncelik_sirasi(bekleyen)
    if len(sirali) <= len(bos):
        return sirali
    sinir_onc = sirali[len(bos) - 1]["oncelik"]
    belirsiz = [h for h in sirali if h["oncelik"] == sinir_onc]
    if len(belirsiz) <= 1 or sirali[len(bos)]["oncelik"] != sinir_onc:
        return sirali[:len(bos)]
    ilgili = [h for h in sirali if h["oncelik"] >= sinir_onc]
    secilen, _, durum = cpsat_plan(t, len(bos), [(y["tahmini_bitis"], y["yerlesme"], y["hasta"]["tani"]) for y in dolu], ilgili)
    if sayac is not None:
        sayac["cozum"] += 1
        if secilen is None: sayac["yedek"] += 1
    return secilen if secilen is not None else sirali[:len(bos)]


POLITIKALAR = {
    "rastgele": (politika_rastgele, "gb"),
    "fcfs_onceliksiz": (politika_onceliksiz, "gb"),
    "fcfs": (politika_fcfs, "gb"),
    "kisa_once_gb": (politika_kisa_once, "gb"),
    "cpsat_medyan": (politika_cpsat, "medyan"),
    "cpsat_lr": (politika_cpsat, "lr"),
    "cpsat_rf": (politika_cpsat, "rf"),
    "cpsat_gb": (politika_cpsat, "gb"),
    "cpsat_q90": (politika_cpsat, "q90"),
    "cpsat_gercek": (politika_cpsat, "gercek"),
    "cpsat_gb_rf": (politika_cpsat, "gb", "rf", "kalan_omur"),
    "risk_once": (politika_risk_once, "gb"),
    "kisa_once_risk1": (politika_kisa_once_risk, "gb"), "kisa_once_risk4": (politika_kisa_once_risk, "gb"),
    "cpsat_risk05": (politika_cpsat, "gb"), "cpsat_risk1": (politika_cpsat, "gb"),
    "cpsat_risk2": (politika_cpsat, "gb"), "cpsat_risk4": (politika_cpsat, "gb"),
}
ALFA = {"kisa_once_risk1": 1.0, "kisa_once_risk4": 4.0,
        "cpsat_risk05": 0.5, "cpsat_risk1": 1.0, "cpsat_risk2": 2.0, "cpsat_risk4": 4.0,
        "cpsat_gb_kad": 0.0, "cpsat_risk1_kad": 1.0, "cpsat_risk1_s3": 1.0, "cpsat_risk1_s7": 1.0,
        "cpsat_risk1_s14": 1.0, "kisa_once_risk1_kad": 1.0}
for _ad in ["cpsat_gb_kad", "cpsat_risk1_kad", "cpsat_risk1_s3", "cpsat_risk1_s7", "cpsat_risk1_s14"]:
    POLITIKALAR[_ad] = (politika_cpsat, "gb")
POLITIKALAR["kisa_once_risk1_kad"] = (politika_kisa_once_risk, "gb")
SINIRLAR = {"cpsat_gb_kad": "kademeli", "cpsat_risk1_kad": "kademeli", "kisa_once_risk1_kad": "kademeli",
            "cpsat_risk1_s3": 3, "cpsat_risk1_s7": 7, "cpsat_risk1_s14": 14}


# simülasyon
def simule_et(akis, politika_adi, tohum=0, detay=False):
    kayit_pol = POLITIKALAR[politika_adi]
    fonk, tahmin_turu = kayit_pol[0], kayit_pol[1]
    tahmin_sut = TAHMIN_SUTUNU[tahmin_turu]
    bos_sut = TAHMIN_SUTUNU[kayit_pol[2] if len(kayit_pol) > 2 else tahmin_turu]
    global KALAN_SURE_MODU, RISK_ALFA, SINIR, RISK_FORMUL
    SINIR = SINIRLAR.get(politika_adi)
    RISK_FORMUL = FORMUL.get(politika_adi, 10)
    RISK_ALFA = ALFA.get(politika_adi, 0.0)
    KALAN_SURE_MODU = kayit_pol[3] if len(kayit_pol) > 3 else "temkinli"
    rng = np.random.default_rng(tohum + 7)
    env = simpy.Environment()
    yataklar = [[{"hasta": None} for _ in range(YATAK_PER_SERVIS)] for _ in range(SERVIS_SAYISI)]
    bekleyen = [[] for _ in range(SERVIS_SAYISI)]
    kayit, ihlal, sayac = {}, [0], {"cozum": 0, "yedek": 0}
    dolu_sure = [0.0]
    son_t = [0.0]
    dolu_sayi = [0]
    olcum_bitis = ISINMA + OLCUM
    hedefler = set(akis.loc[(akis.gelis >= ISINMA) & (akis.gelis < olcum_bitis), "id"])
    bitti = env.event()

    def dolulugu_isle(t):
        a, b = max(son_t[0], ISINMA), min(t, olcum_bitis)
        if b > a: dolu_sure[0] += dolu_sayi[0] * (b - a)
        son_t[0] = t

    def karar(servis):
        t = env.now
        bos = [y for y in yataklar[servis] if y["hasta"] is None]
        if not bos or not bekleyen[servis]: return
        dolu = [y for y in yataklar[servis] if y["hasta"] is not None]
        for h in bekleyen[servis]:
            a = t - h["gelis"] - h["sinir"]; h["asim"] = a if a >= 0 else None
        if fonk is politika_cpsat:
            secilen = fonk(t, servis, bos, bekleyen[servis], dolu, rng, sayac)
        else:
            secilen = fonk(t, servis, bos, bekleyen[servis], dolu, rng)
        kalan = [h for h in bekleyen[servis] if h not in secilen]
        if kalan and secilen and max(h["oncelik"] for h in kalan) > min(h["oncelik"] for h in secilen):
            ihlal[0] += sum(1 for h in secilen if h["oncelik"] < max(k["oncelik"] for k in kalan))
        for h, y in zip(secilen, bos):
            bekleyen[servis].remove(h)
            dolulugu_isle(t); dolu_sayi[0] += 1
            y["hasta"] = h; y["tahmini_bitis"] = t + h["tahmin_bos"]; y["yerlesme"] = t
            kayit[h["id"]]["yerlesme"] = t
            kayit[h["id"]]["yatak"] = f"S{servis + 1}-{yataklar[servis].index(y) + 1:02d}"
            env.process(yatis(servis, y, h))

    def yatis(servis, y, h):
        yield env.timeout(h["gercek"])
        dolulugu_isle(env.now); dolu_sayi[0] -= 1
        y["hasta"] = None
        kayit[h["id"]]["taburcu"] = env.now
        karar(servis)

    def gelisler():
        for r in akis.itertuples(index=False):
            yield env.timeout(r.gelis - env.now)
            h = {"id": r.id, "gelis": r.gelis, "oncelik": int(r.oncelik), "gercek": float(r.los),
                 "tahmin": max(0.5, float(getattr(r, tahmin_sut))), "tahmin_bos": max(0.5, float(getattr(r, bos_sut))),
                 "servis": int(r.servis), "tani": r.tani, "risk": float(_RISK.get(r.tani, 55)), "risk5": float(_RISK5.get(r.tani, 18)), "sinir": hasta_siniri(r.tani), "ref": ref_sinir(r.tani)}
            kayit[h["id"]] = {"gelis": r.gelis, "oncelik": h["oncelik"], "risk": h["risk"], "ref": h["ref"], "yerlesme": None, "taburcu": None,
                              "uzun": float(r.gradyan_artirma) >= UZUN_YATIS,
                              "servis": h["servis"] + 1, "gercek": h["gercek"], "tahmin": h["tahmin"], "tani": h["tani"], "yatak": None}
            bekleyen[h["servis"]].append(h)
            karar(h["servis"])

    def izle():
        while True:
            yield env.timeout(1.0)
            if env.now >= olcum_bitis and all(kayit[i]["yerlesme"] is not None for i in hedefler if i in kayit):
                bitti.succeed(); return

    env.process(gelisler()); env.process(izle())
    env.run(until=simpy.AnyOf(env, [bitti, env.timeout(akis.gelis.max())]))
    dolulugu_isle(env.now)

    k = pd.DataFrame.from_dict(kayit, orient="index")
    k = k.loc[k.index.isin(hedefler)]
    yerlesmeyen = int(k["yerlesme"].isna().sum())
    k = k.dropna(subset=["yerlesme"])
    k["bekleme"] = k["yerlesme"] - k["gelis"]
    w = k["oncelik"].map(AGIRLIK)
    taburcu = sum(1 for v in kayit.values() if v["taburcu"] is not None and ISINMA <= v["taburcu"] < olcum_bitis)
    sonuc = {
        "politika": politika_adi,
        "ort_bekleme": k["bekleme"].mean(),
        "agirlikli_bekleme": (w * k["bekleme"]).sum() / w.sum(),
        "bekleme_acil": k.loc[k.oncelik == 3, "bekleme"].mean(),
        "bekleme_acele": k.loc[k.oncelik == 2, "bekleme"].mean(),
        "bekleme_planli": k.loc[k.oncelik == 1, "bekleme"].mean(),
        "maks_bekleme": k["bekleme"].max(),
        "p95_bekleme": k["bekleme"].quantile(0.95),
        "bekleme_7gun_ustu": int((k["bekleme"] > 7).sum()),
        "bekleme_14gun_ustu": int((k["bekleme"] > 14).sum()),
        "bekleme_uzun": k.loc[k.uzun, "bekleme"].mean(),
        "maks_uzun": k.loc[k.uzun, "bekleme"].max(),
        "uzun_sayisi": int(k.uzun.sum()),
        "risk_agirlikli_bekleme": (k["risk"] * k["bekleme"]).sum() / k["risk"].sum(),
        "bekleme_yuksek_risk": k.loc[k.risk >= YUKSEK_RISK, "bekleme"].mean(),
        "maks_yuksek_risk": k.loc[k.risk >= YUKSEK_RISK, "bekleme"].max(),
        "bekleme_dusuk_risk": k.loc[k.risk < 41, "bekleme"].mean(),
        "bekleme_yr": k.loc[k.ref < np.inf, "bekleme"].mean(),
        "maks_yr": k.loc[k.ref < np.inf, "bekleme"].max(),
        "sinir_asim": int((k.bekleme > k.ref).sum()),
        "kritik_asim": int(((k.ref == 2) & (k.bekleme > 2)).sum()),
        "yr_sayisi": int((k.ref < np.inf).sum()),
        "yuksek_risk_1gun_ustu": int((k.loc[k.risk >= YUKSEK_RISK, "bekleme"] > 1).sum()),
        "doluluk": dolu_sure[0] / (OLCUM * SERVIS_SAYISI * YATAK_PER_SERVIS),
        "oncelik_ihlali": ihlal[0],
        "taburcu": taburcu,
        "kabul": len(k),
        "yerlesmeyen": yerlesmeyen,
        "cpsat_cozum": sayac["cozum"],
        "cpsat_yedek": sayac["yedek"],
    }
    if detay:
        return sonuc, pd.DataFrame.from_dict(kayit, orient="index")
    return sonuc


def tek_deney(arg):
    havuz_yolu, yogunluk, tekrar, politikalar = arg
    havuz = pd.read_parquet(havuz_yolu)
    tohum = 1000 * int(round(yogunluk * 100)) + tekrar
    akis = hasta_akisi(havuz, yogunluk, tohum)
    sonuc = []
    for p in politikalar:
        r = simule_et(akis, p, tohum)
        r.update({"yogunluk": yogunluk, "tekrar": tekrar})
        sonuc.append(r)
    return sonuc


FORMUL = {}
for _ad, _alfa, _f, _sinir in [("r5_a025_kad", 0.25, 5, "kademeli"), ("r5_a05_kad", 0.5, 5, "kademeli"),
                               ("r5_a1_kad", 1.0, 5, "kademeli"), ("r10_a05_kad", 0.5, 10, "kademeli"),
                               ("r5_a05", 0.5, 5, None)]:
    POLITIKALAR[_ad] = (politika_cpsat, "gb"); ALFA[_ad] = _alfa; FORMUL[_ad] = _f
    if _sinir: SINIRLAR[_ad] = _sinir


for _ad, _gun in [("cpsat_gb_w7", 7), ("cpsat_gb_w14", 14)]:
    POLITIKALAR[_ad] = (politika_cpsat, "gb"); SINIRLAR[_ad] = ("hepsi", _gun)
