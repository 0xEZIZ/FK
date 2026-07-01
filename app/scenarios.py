"""
FK-2000 Türgenleşik Ssenariýalary
==================================
Real harby ssenariýalar - Aşgabat goragy
"""

import time
from dataclasses import dataclass
from typing import List, Dict, Callable

@dataclass
class ScenarioStep:
    """Ssenariýanyň bir ädimi."""
    step_number: int
    title: str
    description: str
    required_actions: List[str]  # Gerek bolan hereketler
    time_limit: int  # Sekuntda
    points: int  # Bal
    hints: List[str]  # Maslahatlar

@dataclass
class Scenario:
    """Türgenleşik ssenariýasy."""
    id: str
    title: str
    description: str
    difficulty: str  # "easy", "medium", "hard"
    briefing: str
    steps: List[ScenarioStep]
    total_points: int
    time_limit: int  # Umumy wagt çäklendirmesi (sekunt)

# ══════════════════════════════════════════════════════════
#  SSENARIÝ 1: AŞGABATDAN RAKETA GELÝÄR
# ══════════════════════════════════════════════════════════

SCENARIO_1 = Scenario(
    id="ashgabat_missile_1",
    title="Aşgabatdan Raketa Gelýär",
    difficulty="medium",
    description="Duşman raketa Aşgabadyň demirgazygyndan gelýär. Şäheri goramaly!",
    briefing="""
╔══════════════════════════════════════════════════════════╗
║           🎯 TÜRGENLEŞIK SSENARIÝASY #1                 ║
║                                                          ║
║  ÝAGDAÝ:                                                ║
║  Aşgabadyň demirgazyk tarapyndan duşman raketa          ║
║  ýüze çykaryldy. Şäheri goramak üçin FK-2000           ║
║  ulgamyny ulanyp, raketa ýok etmeli.                   ║
║                                                          ║
║  NYŞAN MAGLUMATLARY:                                    ║
║  • Görnüşi: Ballistik raketa                           ║
║  • Tizlik: 800 m/s                                      ║
║  • Beýiklik: 8000 m                                     ║
║  • Aralyk: 25 km (başlangyç)                           ║
║  • Ugur: Demirgazyk → Günorta                          ║
║                                                          ║
║  WEZIPE:                                                ║
║  1. Ulgamy işe goşmak                                   ║
║  2. Nyşany tapmak we yzarlamak                         ║
║  3. Atyş rugsadyny almak                               ║
║  4. Raketa bilen ýok etmek                             ║
║                                                          ║
║  WAGT ÇÄKLENDIRMESI: 120 sekunt                        ║
║  MAKSIMAL BAL: 1000                                     ║
╚══════════════════════════════════════════════════════════╝
    """,
    steps=[
        ScenarioStep(
            step_number=1,
            title="Ulgamy Işe Goşmak",
            description="FK-2000 ulgamyny işe goşuň we taýýarlaň",
            required_actions=[
                "power_on",      # Elektrik açmak
                "combat_mode",   # Sowuş düzgüni
            ],
            time_limit=15,
            points=100,
            hints=[
                "💡 Ilki bilen elektrik üpjünçiligini açyň",
                "💡 Soňra sowuş düzgünini işe goşuň",
                "💡 Ulgam taýýar bolanda ýaşyl çyra ýanar",
            ]
        ),
        ScenarioStep(
            step_number=2,
            title="Gözleg Radary (RLSN)",
            description="RLSN-i işe goşup, nyşany gözläň",
            required_actions=[
                "rlsn_on",       # RLSN açmak
                "rlsn_rotate",   # Aýlanmak
            ],
            time_limit=20,
            points=150,
            hints=[
                "💡 RLSN GÖZLEG düwmesine basyň",
                "💡 RLSN AÝLANMA düwmesine basyň",
                "💡 Radar aýlanyp başlar we nyşany gözler",
            ]
        ),
        ScenarioStep(
            step_number=3,
            title="Nyşany Ýüze Çykarmak",
            description="Duşman raketany tapyň",
            required_actions=[
                "target_detected",  # Nyşan tapyldy
            ],
            time_limit=15,
            points=150,
            hints=[
                "💡 Radar ekranyna seret",
                "💡 Demirgazyk tarapdan signal gelýär",
                "💡 Nyşan sary reňkde görkeziler",
            ]
        ),
        ScenarioStep(
            step_number=4,
            title="Yzarlaýyş Radary (RLSO)",
            description="RLSO-ny işe goşup, nyşany tutup yzarlaň",
            required_actions=[
                "rlso_on",       # RLSO açmak
                "rlso_track",    # Yzarlamak
            ],
            time_limit=20,
            points=200,
            hints=[
                "💡 RLSO YZARLAMA düwmesine basyň",
                "💡 RLSO TUTMAK düwmesine basyň",
                "💡 Nyşan tutulandan soň gyzyl reňke öwrüler",
            ]
        ),
        ScenarioStep(
            step_number=5,
            title="Atyş Taýýarlygy",
            description="Atyş rugsadyny alyň",
            required_actions=[
                "fire_permission",  # Atyş rugsady (raketa RLSO tutandan soň awtomatik taýýar)
            ],
            time_limit=15,
            points=150,
            hints=[
                "💡 ATYŞ RUGSADY düwmesine basyň",
                "💡 Raketa RLSO tutandan soň awtomatik taýýar",
                "💡 Parametrler panelinde 'RUGSAT' ýazgysyny görüň",
            ]
        ),
        ScenarioStep(
            step_number=6,
            title="Raketa Uçurmak",
            description="Duşman raketany ýok ediň!",
            required_actions=[
                "fire_missile",  # Raketa uçurmak
            ],
            time_limit=10,
            points=250,
            hints=[
                "💡 'RAKETA UÇUR' düwmesine basyň",
                "💡 Raketa uçurylandan soň yzarlaň",
                "💡 Urgy netijesini barlaň",
            ]
        ),
    ],
    total_points=1000,
    time_limit=120
)

# ══════════════════════════════════════════════════════════
#  SSENARIÝ 2: BIRNÄÇE NYŞAN
# ══════════════════════════════════════════════════════════

SCENARIO_2 = Scenario(
    id="multiple_targets",
    title="Birnäçe Nyşan - Howp Bahalandyrmak",
    difficulty="hard",
    description="3 sany duşman uçary. Haýsyny ilki urmaly?",
    briefing="""
╔══════════════════════════════════════════════════════════╗
║           🎯 TÜRGENLEŞIK SSENARIÝASY #2                 ║
║                                                          ║
║  ÝAGDAÝ:                                                ║
║  3 sany duşman uçary dürli ugurlardan gelýär.          ║
║  Diňe 2 sany raketa bar. Dogry karar bermeli!         ║
║                                                          ║
║  NYŞANLAR:                                              ║
║  🔴 Nyşan A: Tiz uçar (900 m/s), ýakyn (10 km)        ║
║  🟡 Nyşan B: Orta tizlik (600 m/s), orta (15 km)      ║
║  🟢 Nyşan C: Haýal (400 m/s), uzak (20 km)            ║
║                                                          ║
║  WEZIPE:                                                ║
║  Howp derejesine baha berip, dogry tertipde urmak      ║
║                                                          ║
║  WAGT: 90 sekunt                                        ║
║  BAL: 1500                                              ║
╚══════════════════════════════════════════════════════════╝
    """,
    steps=[
        ScenarioStep(
            step_number=1,
            title="Ulgamy Işe Goşmak",
            description="FK-2000 ulgamyny işe goşuň",
            required_actions=["power_on", "combat_mode"],
            time_limit=15,
            points=100,
            hints=[
                "💡 Elektrik açyň",
                "💡 Söweş düzgünini işe goşuň",
            ]
        ),
        ScenarioStep(
            step_number=2,
            title="RLSN Gözleg Radary",
            description="RLSN-i açyp, aýlanmany başladyň",
            required_actions=["rlsn_on", "rlsn_rotate"],
            time_limit=15,
            points=150,
            hints=[
                "💡 RLSN GÖZLEG düwmesine basyň",
                "💡 RLSN AÝLANMA düwmesine basyň",
            ]
        ),
        ScenarioStep(
            step_number=3,
            title="Nyşanlary Tapmak",
            description="3 sany duşman uçaryny tapyň (NYŞAN DÖRET basyň)",
            required_actions=["target_detected"],
            time_limit=20,
            points=200,
            hints=[
                "💡 Radar ekranyna serediň",
                "💡 NYŞAN DÖRET düwmesine basyň",
                "💡 Nyşan tapylandan soň RLSO-a geçiň",
            ]
        ),
        ScenarioStep(
            step_number=4,
            title="RLSO bilen Yzarlamak",
            description="Iň ýakyn nyşany RLSO bilen tutuň",
            required_actions=["rlso_on", "rlso_track"],
            time_limit=20,
            points=250,
            hints=[
                "💡 RLSO YZARLAMA düwmesine basyň",
                "💡 RLSO TUTMAK düwmesine basyň",
                "💡 Ilki iň ýakyn nyşany urmaly!",
            ]
        ),
        ScenarioStep(
            step_number=5,
            title="Birinji Nyşany Urmak",
            description="Atyş rugsady alyp, raketa uçuryň",
            required_actions=["fire_permission", "fire_missile"],
            time_limit=20,
            points=400,
            hints=[
                "💡 ATYŞ RUGSADY düwmesine basyň",
                "💡 RAKETA UÇUR düwmesine basyň",
                "💡 Her raketa gymmat — ýalňyşmaň!",
            ]
        ),
        ScenarioStep(
            step_number=6,
            title="Ikinji Nyşany Urmak",
            description="Täze nyşan dörediň we ony hem ýok ediň",
            required_actions=["fire_missile"],
            time_limit=25,
            points=400,
            hints=[
                "💡 NYŞAN DÖRET bilen täze nyşan dörediň",
                "💡 RLSO TUTMAK bilen tutuň",
                "💡 ATYŞ RUGSADY + RAKETA UÇUR",
            ]
        ),
    ],
    total_points=1500,
    time_limit=90
)

# ══════════════════════════════════════════════════════════
#  SSENARIÝ 3: GIJE HÜJÜMI
# ══════════════════════════════════════════════════════════

SCENARIO_3 = Scenario(
    id="night_attack",
    title="Gije Hüjümi - OEO Ulanmak",
    difficulty="hard",
    description="Gije wagtynda pes beýiklikde uçýan nyşan",
    briefing="""
╔══════════════════════════════════════════════════════════╗
║           🎯 TÜRGENLEŞIK SSENARIÝASY #3                 ║
║                                                          ║
║  ÝAGDAÝ:                                                ║
║  Gije sagat 02:00. Duşman pes beýiklikde uçýan         ║
║  wertolet bilen hüjüm edýär. Radar kyn görýär.         ║
║                                                          ║
║  NYŞAN:                                                 ║
║  • Görnüşi: Harby wertolet                             ║
║  • Beýiklik: 500 m (gaty pes!)                         ║
║  • Tizlik: 250 m/s                                      ║
║  • Şertler: Gije, bulutly                              ║
║                                                          ║
║  WEZIPE:                                                ║
║  OEE (Optiki-Elektron Enjam) ulanyp tapmak we urmak    ║
║                                                          ║
║  WAGT: 150 sekunt                                       ║
║  BAL: 2000                                              ║
╚══════════════════════════════════════════════════════════╝
    """,
    steps=[
        ScenarioStep(
            step_number=1,
            title="Ulgamy Işe Goşmak",
            description="FK-2000 ulgamyny işe goşuň",
            required_actions=["power_on", "combat_mode"],
            time_limit=15,
            points=100,
            hints=[
                "💡 Elektrik açyň",
                "💡 Söweş düzgünini işe goşuň",
            ]
        ),
        ScenarioStep(
            step_number=2,
            title="OEO Ulgamy Açmak",
            description="OEO ulgamyny açyň — gije radardan has gowy görýär",
            required_actions=["oeo_on"],
            time_limit=15,
            points=150,
            hints=[
                "💡 OEO AÇYK düwmesine basyň",
                "💡 Gije wagtynda OEO IR kamera has netijeli",
            ]
        ),
        ScenarioStep(
            step_number=3,
            title="IR Kamera we Gije Düzgüni",
            description="IR kamerasyny açyp, gije düzgünine geçiň",
            required_actions=["oeo_ir", "oeo_mode"],
            time_limit=20,
            points=200,
            hints=[
                "💡 IR KAMERA düwmesine basyň",
                "💡 GIJE/GÜNDIZ düwmesi bilen düzgüni saýlaň",
                "💡 IR kamera 16km aralykda görýär",
            ]
        ),
        ScenarioStep(
            step_number=4,
            title="RLSN bilen Nyşan Tapmak",
            description="RLSN-i açyp, pes beýiklikdäki nyşany tapyň",
            required_actions=["rlsn_on", "rlsn_rotate", "target_detected"],
            time_limit=25,
            points=250,
            hints=[
                "💡 RLSN GÖZLEG düwmesine basyň",
                "💡 RLSN AÝLANMA düwmesine basyň",
                "💡 NYŞAN DÖRET düwmesine basyň",
            ]
        ),
        ScenarioStep(
            step_number=5,
            title="Lazer Aralyk Ölçemek",
            description="OEO lazeri bilen nyşanyň takyk aralygyny ölçäň",
            required_actions=["oeo_laser"],
            time_limit=15,
            points=200,
            hints=[
                "💡 LAZER ARALYK düwmesine basyň",
                "💡 Lazer 15km aralykda takyk ölçeýär",
                "💡 Takyklyk: 5 metr",
            ]
        ),
        ScenarioStep(
            step_number=6,
            title="RLSO bilen Tutmak we Urmak",
            description="RLSO bilen nyşany tutuň, atyş rugsady alyň we uruň",
            required_actions=["rlso_on", "rlso_track", "fire_permission", "fire_missile"],
            time_limit=30,
            points=500,
            hints=[
                "💡 RLSO YZARLAMA → RLSO TUTMAK",
                "💡 ATYŞ RUGSADY düwmesine basyň",
                "💡 RAKETA UÇUR düwmesine basyň",
                "💡 Pes beýiklik — ýalňyşlyga ýol ýok!",
            ]
        ),
        ScenarioStep(
            step_number=7,
            title="Wertolety Ýok Etmek",
            description="Eger raketa degmedik bolsa, puşka bilen uruň (1.5km ýakynlaşanda)",
            required_actions=["fire_cannon"],
            time_limit=30,
            points=600,
            hints=[
                "💡 Eger nyşan ýakynlaşsa OT ATYŞ ulanyň",
                "💡 Puşka aralygy: 1.5 km",
                "💡 Ýa-da NYŞAN DÖRET bilen ýakyn nyşan dörediň we uruň",
            ]
        ),
    ],
    total_points=2000,
    time_limit=150
)

# ══════════════════════════════════════════════════════════
#  ÄHLI SSENARIÝALAR
# ══════════════════════════════════════════════════════════

ALL_SCENARIOS = [
    SCENARIO_1,
    SCENARIO_2,
    SCENARIO_3,
]

def get_scenario(scenario_id: str) -> Scenario:
    """Ssenariýany ID boýunça almak."""
    for scenario in ALL_SCENARIOS:
        if scenario.id == scenario_id:
            return scenario
    return None

def get_scenarios_by_difficulty(difficulty: str) -> List[Scenario]:
    """Kynlyk derejesine görä ssenariýalar."""
    return [s for s in ALL_SCENARIOS if s.difficulty == difficulty]
