import { renderTripMap, destroyMap } from "./map.js";

const POPULAR_COUNTRIES = [
  "India",
  "Japan",
  "United States",
  "France",
  "Italy",
  "United Kingdom",
  "Thailand",
  "Australia",
  "Germany",
  "Spain",
];

const TRANSPORT_MODES = [
  { id: "car", label: "Car" },
  { id: "train", label: "Train" },
  { id: "flight", label: "Flight" },
  { id: "motorcycle", label: "Bike / Motorcycle" },
  { id: "mixed", label: "Mixed" },
];

const COUNTRY_TIME_RECS = {
  india: { val: 2, unit: "months", label: "2–3 months", reason: "28 states + Delhi (~12,900 km) — 2–3 days per hub plus travel time." },
  japan: { val: 14, unit: "days", label: "14–21 days", reason: "8 major regions from Tokyo to Kyoto, Osaka, Hokkaido & Okinawa." },
  "united states": { val: 1, unit: "months", label: "1–2 months", reason: "Coast-to-coast across 11 major cities & national parks." },
  usa: { val: 1, unit: "months", label: "1–2 months", reason: "Coast-to-coast across 11 major cities & national parks." },
  france: { val: 12, unit: "days", label: "10–14 days", reason: "8 regions from Paris and Normandy to the Alps and Riviera." },
  italy: { val: 12, unit: "days", label: "10–14 days", reason: "6 classic stops from Milan & Venice to Rome, Naples & Sicily." },
  "united kingdom": { val: 10, unit: "days", label: "10–14 days", reason: "7 stops spanning London, Oxford, Bath, Lake District & Scotland." },
  uk: { val: 10, unit: "days", label: "10–14 days", reason: "7 stops spanning London, Oxford, Bath, Lake District & Scotland." },
  thailand: { val: 12, unit: "days", label: "10–14 days", reason: "5 key stops from Bangkok & Chiang Mai to Phuket, Krabi & Samui." },
  australia: { val: 21, unit: "days", label: "3–4 weeks", reason: "6 vast stops including Sydney, Melbourne, Barrier Reef, Uluru & Perth." },
  germany: { val: 10, unit: "days", label: "10–12 days", reason: "5 major cities from Berlin & Hamburg to Munich & the Rhine." },
  spain: { val: 10, unit: "days", label: "10–14 days", reason: "5 highlights across Barcelona, Madrid, Valencia, Seville & Granada." },
};

function getCountryTimeRec(country) {
  const k = (country || "").trim().toLowerCase();
  return (
    COUNTRY_TIME_RECS[k] || {
      val: 10,
      unit: "days",
      label: "7–14 days",
      reason: "Good starting duration for a flexible trip — you can adjust days, months, or years anytime.",
    }
  );
}

const FX_RATES_FROM_EUR = {
  EUR: { symbol: "€", rate: 1, name: "Euro (EUR)" },
  USD: { symbol: "$", rate: 1.09, name: "US Dollar (USD)" },
  INR: { symbol: "₹", rate: 91, name: "Indian Rupee (INR)" },
  GBP: { symbol: "£", rate: 0.85, name: "British Pound (GBP)" },
  JPY: { symbol: "¥", rate: 164, name: "Japanese Yen (JPY)" },
  AUD: { symbol: "A$", rate: 1.66, name: "Australian Dollar (AUD)" },
  CAD: { symbol: "C$", rate: 1.49, name: "Canadian Dollar (CAD)" },
  AED: { symbol: "AED ", rate: 4.0, name: "UAE Dirham (AED)" },
  CHF: { symbol: "CHF ", rate: 0.94, name: "Swiss Franc (CHF)" },
  THB: { symbol: "฿", rate: 38, name: "Thai Baht (THB)" },
};

const ADVENTURE_CATALOG = [
  {
    id: "skiing",
    name: "Skiing & Snowboarding",
    icon: "⛷️",
    level: "Beginner → Pro",
    trial_eur: 95,
    learn_eur: 650,
    master_eur: 4500,
    cert: "PSIA (USA) · BASI (UK) · CSIA (Canada) · ISIA",
    cert_steps: "Level 1 instructor course (5–10 days) → pass skiing & teaching exam → Level 2/3 for full mountain & international jobs.",
    destinations: "Budget: Bansko (Bulgaria), Gulmarg (India), Georgia · Iconic: Chamonix (France), Zermatt (Switzerland), Niseko (Japan)",
    career: "Ski Instructor, Patrol, Avalanche Guide, Resort Coach (seasonal €2,000–€5,000+/month).",
  },
  {
    id: "surfing",
    name: "Surfing",
    icon: "🏄",
    level: "Easy → Pro",
    trial_eur: 40,
    learn_eur: 350,
    master_eur: 2200,
    cert: "ISA (International Surfing Association) · ASI",
    cert_steps: "Surf rescue/lifesaver certificate + ISA Level 1 Coaching course (2 days) + 20 practical coaching hours.",
    destinations: "Budget: Sri Lanka, Bali (Indonesia), Varkala/Mulki (India) · Iconic: Nazaré (Portugal), Gold Coast (Australia), Hawaii (USA)",
    career: "Surf Coach, Surf Camp Founder, Lifeguard, Surf Photographer (€1,500–€4,000/month).",
  },
  {
    id: "jetski",
    name: "Jet Skiing / PWC",
    icon: "🚤",
    level: "Easy → Moderate",
    trial_eur: 70,
    learn_eur: 280,
    master_eur: 1400,
    cert: "RYA Personal Watercraft (PWC) · NASBLA (USA)",
    cert_steps: "1-day RYA PWC safety & handling course → VHF radio license → Watersports instructor endorsement.",
    destinations: "Budget: Goa (India), Pattaya/Phuket (Thailand), Tenerife (Spain) · Iconic: Dubai (UAE), Miami (USA), Gold Coast (Australia)",
    career: "Watersports Instructor, Coastal Rescue Driver, Marina Operations (€1,800–€3,800/month).",
  },
  {
    id: "diving",
    name: "Scuba Diving & Open-Water Swimming",
    icon: "🤿",
    level: "Beginner → Pro",
    trial_eur: 65,
    learn_eur: 380,
    master_eur: 3800,
    cert: "PADI · SSI · NAUI",
    cert_steps: "Open Water Diver (3–4 days) → Advanced → Rescue Diver → Divemaster (60+ logged dives) → Open Water Scuba Instructor (OWSI).",
    destinations: "Budget: Koh Tao (Thailand), Havelock/Andamans (India), Dahab (Egypt) · Iconic: Great Barrier Reef (Australia), Maldives, Raja Ampat",
    career: "Divemaster, Scuba Instructor, Underwater Photographer, Marine Conservation Guide (€1,200–€4,000+/month).",
  },
  {
    id: "skydiving",
    name: "Skydiving",
    icon: "🪂",
    level: "Thrill → Pro",
    trial_eur: 220,
    learn_eur: 1850,
    master_eur: 9500,
    cert: "USPA (USA) · BPA (UK) · APF (Australia)",
    cert_steps: "Tandem jump → AFF course (7–8 jumps) → A-License (25 jumps) → B/C/D Licenses → Tandem/AFF Instructor (500+ jumps).",
    destinations: "Budget: Empuriabrava (Spain), Mysore/Aamby Valley (India) · Iconic: Interlaken (Switzerland), Queenstown (NZ), Dubai (UAE)",
    career: "Tandem Master, AFF Instructor, Camera Flyer, Dropzone Rigging Tech (€3,000–€6,500+/month).",
  },
  {
    id: "paragliding",
    name: "Paragliding",
    icon: "🪁",
    level: "Moderate → Pro",
    trial_eur: 95,
    learn_eur: 950,
    master_eur: 5200,
    cert: "APPI · BHPA (UK) · USHPA (USA) · IPPI",
    cert_steps: "Discovery flight → P1/P2 (Club Pilot, ~2 weeks) → P3/P4 thermalling & cross-country → Tandem Commercial Pilot License.",
    destinations: "Budget: Bir Billing (India), Ölüdeniz (Turkey), Pokhara (Nepal) · Iconic: Annecy/Chamonix (France), Interlaken (Switzerland)",
    career: "Commercial Tandem Pilot, Paragliding Instructor, Cross-Country Guide (€2,000–€5,500/month).",
  },
  {
    id: "climbing",
    name: "Rock Climbing & Mountaineering",
    icon: "🧗",
    level: "Beginner → Pro",
    trial_eur: 35,
    learn_eur: 450,
    master_eur: 6500,
    cert: "AMGA · UIAA · BMC · NIM/HMI (India)",
    cert_steps: "Indoor/Top-rope course → Lead climbing & anchors → Single Pitch Instructor (SPI) → Full Mountain Guide (IFMGA).",
    destinations: "Budget: Hampi (India), Tonsai/Krabi (Thailand), Kalymnos (Greece) · Iconic: Chamonix (France), Yosemite (USA), Dolomites (Italy)",
    career: "Climbing Coach, Mountain Guide, Expedition Leader, Rope-Access Tech (€2,500–€6,000+/month).",
  },
  {
    id: "rafting",
    name: "White-Water Rafting & Kayaking",
    icon: "🚣",
    level: "Easy → Thrill",
    trial_eur: 35,
    learn_eur: 420,
    master_eur: 2600,
    cert: "IRF (International Rafting Federation) · ACA",
    cert_steps: "Swiftwater rescue course + First Aid/CPR → IRF Guide Class III → Class IV/V Expedition Guide & Trip Leader.",
    destinations: "Budget: Rishikesh (India), Trishuli (Nepal), Jinja (Uganda) · Iconic: Zambezi (Zambia), Colorado River (USA), Futaleufú (Chile)",
    career: "River Guide, Kayaking Instructor, Rescue Specialist (€1,500–€3,800/month).",
  },
  {
    id: "kitesurfing",
    name: "Kitesurfing",
    icon: "🌬️",
    level: "Moderate → Pro",
    trial_eur: 85,
    learn_eur: 480,
    master_eur: 2900,
    cert: "IKO (International Kiteboarding Organization) · BKSA",
    cert_steps: "IKO Level 1–3 riding course (9–12 hrs) → Assistant Instructor (ATC) → IKO Level 1 Instructor (ITC).",
    destinations: "Budget: Tarifa (Spain), Rameswaram (India), Mui Ne (Vietnam) · Iconic: Maui (USA), Cape Town (South Africa), Cabarete",
    career: "Kite Instructor, Beach Club Manager, Gear Tester (€1,800–€4,500/month).",
  },
  {
    id: "bungee",
    name: "Bungee Jumping & Canyon Swing",
    icon: "🎢",
    level: "Thrill",
    trial_eur: 80,
    learn_eur: 600,
    master_eur: 2500,
    cert: "Rigging & Safety Standards (EN 12572 / AS/NZS 5848)",
    cert_steps: "No jumper license required. For careers: complete height-safety, rope-rigging & first-aid certification with an operator.",
    destinations: "Budget: Rishikesh (India), Pokhara (Nepal), Victoria Falls (Zimbabwe) · Iconic: Queenstown (NZ), Verzasca Dam (Switzerland)",
    career: "Jump Master, Rigging Safety Officer, Action Camera Operator (€1,800–€4,000/month).",
  },
  // --- MORE AIR ADVENTURES ---
  {
    id: "hang-gliding",
    name: "Hang Gliding",
    icon: "🪽",
    level: "Thrill → Pro",
    trial_eur: 140,
    learn_eur: 1100,
    master_eur: 5800,
    cert: "USHPA · BHPA · HGFA · IPPI",
    cert_steps: "Discovery tandem → H1/H2 Novice & Club Pilot → thermalling & cross-country rating → Tandem Instructor.",
    destinations: "Rio de Janeiro (Brazil), Queenstown (NZ), Interlaken (Switzerland), Lookout Mountain (USA)",
    career: "Tandem Hang Gliding Pilot, Flight Instructor, Air Sports Guide (€2,000–€5,000/month).",
  },
  {
    id: "wingsuit",
    name: "Wingsuit Flying",
    icon: "🦇",
    level: "Extreme",
    trial_eur: 260,
    learn_eur: 2200,
    master_eur: 12000,
    cert: "USPA / BPA (Requires 200+ skydives first)",
    cert_steps: "Earn Skydiving A–C Licenses (200 jumps) → First Flight Course (FFC) with certified wingsuit coach → formation & BASE transition.",
    destinations: "Chamonix (France), Lauterbrunnen (Switzerland), Empuriabrava (Spain), Moab (USA)",
    career: "Wingsuit Coach, Aerial Stunt Performer, Cinema Camera Flyer (€3,500–€8,000+/month).",
  },
  {
    id: "hot-air-balloon",
    name: "Hot Air Ballooning",
    icon: "🎈",
    level: "Easy → Pro",
    trial_eur: 180,
    learn_eur: 3500,
    master_eur: 14000,
    cert: "FAA / EASA / CAA Commercial Balloon Pilot License",
    cert_steps: "Private Balloon Pilot (10–16 flight hrs + exam) → Commercial Pilot (35+ flight hrs + checkride).",
    destinations: "Cappadocia (Turkey), Luxor (Egypt), Serengeti (Tanzania), Albuquerque (USA)",
    career: "Commercial Balloon Pilot, Crew Chief, Tourism Operator (€2,500–€6,000/month).",
  },
  {
    id: "paramotoring",
    name: "Paramotoring (Powered Paragliding)",
    icon: "🪂",
    level: "Moderate → Pro",
    trial_eur: 160,
    learn_eur: 1800,
    master_eur: 6000,
    cert: "USPPA · BHPA · APPI PPG",
    cert_steps: "PPG1 ground handling → PPG2 solo flights (25+ flights) → PPG3 cross-country → Certified Instructor.",
    destinations: "Ölüdeniz (Turkey), Algarve (Portugal), Goa (India), Florida (USA)",
    career: "PPG Instructor, Aerial Photography Pilot, Demo Pilot (€2,000–€4,500/month).",
  },
  {
    id: "helicopter-tour",
    name: "Helicopter Touring & Flying",
    icon: "🚁",
    level: "Beginner → Pro",
    trial_eur: 220,
    learn_eur: 9000,
    master_eur: 55000,
    cert: "FAA / EASA / DGCA PPL(H) & CPL(H)",
    cert_steps: "Discovery flight → Private Pilot License PPL(H) (45+ hrs) → Commercial CPL(H) (150+ hrs).",
    destinations: "Hawaii (USA), Queenstown (NZ), Grand Canyon (USA), Everest Base Camp (Nepal)",
    career: "Tour Pilot, Mountain Rescue Pilot, Offshore/Charter Pilot (€4,000–€12,000+/month).",
  },
  {
    id: "microlight",
    name: "Microlight & Ultralight Flying",
    icon: "🛩️",
    level: "Moderate → Pro",
    trial_eur: 110,
    learn_eur: 3200,
    master_eur: 12000,
    cert: "NPPL(M) · EASA UL · National Aero Club",
    cert_steps: "25+ training flight hours, ground theory exams, solo navigation & flight test.",
    destinations: "Pokhara (Nepal), Mysore (India), Cotswolds (UK), Victoria Falls (Zimbabwe)",
    career: "Scenic Flight Pilot, Flight Instructor (€2,200–€5,000/month).",
  },
  {
    id: "zipline",
    name: "Ziplining & Canopy Tours",
    icon: "🌲",
    level: "Easy",
    trial_eur: 35,
    learn_eur: 280,
    master_eur: 1500,
    cert: "ACCT / ERCA Course Inspector & Guide",
    cert_steps: "Complete rope-course rescue training, harness inspection, and First Aid.",
    destinations: "Monteverde (Costa Rica), Chiang Mai (Thailand), Rishikesh (India), Ras Al Khaimah (UAE)",
    career: "Canopy Guide, Safety Inspector, Adventure Park Supervisor (€1,400–€3,200/month).",
  },
  {
    id: "base-jumping",
    name: "BASE Jumping",
    icon: "🪨",
    level: "Extreme",
    trial_eur: 350,
    learn_eur: 2800,
    master_eur: 15000,
    cert: "Prerequisite: 200–500 skydives + First Jump Course (FJC)",
    cert_steps: "Build strong skydiving canopy accuracy → complete FJC at legal bridge (e.g. Perrine Bridge, USA).",
    destinations: "Twin Falls (USA), Lauterbrunnen (Switzerland), Kuala Lumpur (Malaysia), Kjerag (Norway)",
    career: "Stunt Coordinator, Rigging Specialist, Extreme Athlete (high risk; sponsorship/film).",
  },
  // --- MORE WATER & UNDERWATER ---
  {
    id: "freediving",
    name: "Freediving (Breath-Hold Diving)",
    icon: "🫧",
    level: "Beginner → Pro",
    trial_eur: 70,
    learn_eur: 360,
    master_eur: 3200,
    cert: "AIDA · PADI Freediver · SSI · Molchanovs",
    cert_steps: "Level 1 (10–20m) → Level 2/3 (30–40m) → Rescue/Safety → Freediving Instructor.",
    destinations: "Dahab (Egypt), Koh Tao (Thailand), Amed/Bali (Indonesia), Panglao (Philippines)",
    career: "Freediving Instructor, Safety Diver, Underwater Model/Filmmaker (€1,500–€4,500/month).",
  },
  {
    id: "snorkeling",
    name: "Reef Snorkeling & Wildlife Swims",
    icon: "🐠",
    level: "Easy",
    trial_eur: 25,
    learn_eur: 120,
    master_eur: 900,
    cert: "PADI Skin Diver · SSI Snorkel Guide",
    cert_steps: "Learn breath control, finning, reef safety, and water rescue basics.",
    destinations: "Great Barrier Reef (Australia), Maldives, Silfra (Iceland), Andamans (India)",
    career: "Snorkel Guide, Marine Tour Host, Reef Conservationist (€1,200–€2,800/month).",
  },
  {
    id: "cave-diving",
    name: "Cavern & Cave Diving",
    icon: "🕳️",
    level: "Extreme",
    trial_eur: 150,
    learn_eur: 1400,
    master_eur: 6500,
    cert: "TDI · GUE · IANTD · NSS-CDS",
    cert_steps: "Advanced Open Water + Nitrox → Cavern Diver → Intro to Cave → Full Cave Diver.",
    destinations: "Tulum Cenotes (Mexico), Florida Springs (USA), Lot (France), Sardinia (Italy)",
    career: "Technical Cave Instructor, Exploration Guide (€2,500–€6,000/month).",
  },
  {
    id: "open-water-swimming",
    name: "Open-Water & Channel Swimming",
    icon: "🏊",
    level: "Easy → Pro",
    trial_eur: 20,
    learn_eur: 250,
    master_eur: 1800,
    cert: "WOWSA · Swim England Open Water Coach",
    cert_steps: "Build endurance & sighting → cold-water acclimatization → Open Water Coaching cert.",
    destinations: "Lake Geneva (Switzerland), Greek Islands, English Channel (UK/France), Kona (Hawaii)",
    career: "Open-Water Coach, Safety Escort, Swim Holiday Guide (€1,500–€3,500/month).",
  },
  {
    id: "sailing",
    name: "Sailing & Yachting",
    icon: "⛵",
    level: "Beginner → Pro",
    trial_eur: 80,
    learn_eur: 850,
    master_eur: 7500,
    cert: "RYA Day Skipper · Yachtmaster · ASA",
    cert_steps: "Competent Crew → Day Skipper → Coastal Skipper → RYA Yachtmaster Offshore (2,500+ NM).",
    destinations: "Croatia, Greece, British Virgin Islands, Goa/Mumbai (India), Algarve (Portugal)",
    career: "Charter Skipper, Superyacht Captain, Sailing Instructor (€2,500–€10,000+/month).",
  },
  {
    id: "windsurfing",
    name: "Windsurfing",
    icon: "🏄‍♂️",
    level: "Moderate → Pro",
    trial_eur: 55,
    learn_eur: 380,
    master_eur: 2200,
    cert: "RYA Windsurfing · VDWS",
    cert_steps: "Start Windsurfing → Fastfwd/Intermediate → Powerboat safety → Windsurfing Instructor.",
    destinations: "Tarifa (Spain), Lake Garda (Italy), Maui (USA), Vassiliki (Greece)",
    career: "Windsurfing Instructor, Beach Center Lead (€1,500–€3,200/month).",
  },
  {
    id: "wakeboarding",
    name: "Wakeboarding & Waterskiing",
    icon: "🌊",
    level: "Easy → Moderate",
    trial_eur: 45,
    learn_eur: 300,
    master_eur: 1900,
    cert: "BWSW · IWWF Coaching License",
    cert_steps: "Cable/boat beginner sessions → tricks & jumps → coaching & boat-driver license.",
    destinations: "Dubai (UAE), Orlando (USA), Phuket (Thailand), Annecy (France)",
    career: "Wake Park Coach, Boat Driver (€1,500–€3,500/month).",
  },
  {
    id: "paddleboarding",
    name: "Stand-Up Paddleboarding (SUP)",
    icon: "🛶",
    level: "Easy",
    trial_eur: 25,
    learn_eur: 180,
    master_eur: 1200,
    cert: "ISA SUP · ASI · BSUPA",
    cert_steps: "1-day paddling & water safety → SUP Instructor Level 1 + First Aid.",
    destinations: "Kerala (India), Lisbon (Portugal), Lake Bled (Slovenia), Maui (USA)",
    career: "SUP Tour Guide, SUP Yoga Instructor (€1,200–€2,800/month).",
  },
  {
    id: "sea-kayaking",
    name: "Sea Kayaking & Touring",
    icon: "🚣",
    level: "Easy → Moderate",
    trial_eur: 45,
    learn_eur: 320,
    master_eur: 2100,
    cert: "ACA · British Canoeing Sea Kayak Award",
    cert_steps: "Basic strokes & wet exits → navigation & tides → Sea Kayak Leader.",
    destinations: "Norwegian Fjords, Ha Long Bay (Vietnam), Krabi (Thailand), Vancouver Island (Canada)",
    career: "Coastal Kayak Guide, Expedition Leader (€1,600–€3,800/month).",
  },
  {
    id: "canyoning",
    name: "Canyoning / Canyoneering",
    icon: "💦",
    level: "Moderate → Thrill",
    trial_eur: 75,
    learn_eur: 600,
    master_eur: 3800,
    cert: "ICOpro · ACA Canyoneering · UIAA",
    cert_steps: "Guided rappel/jump canyon → rope & swiftwater rescue → Canyoning Guide cert.",
    destinations: "Interlaken (Switzerland), Madeira (Portugal), Sierra de Guara (Spain), Zion (USA)",
    career: "Canyoning Guide, Rescue Trainer (€2,000–€4,200/month).",
  },
  {
    id: "flyboarding",
    name: "Flyboarding (Hydroflight)",
    icon: "🚀",
    level: "Moderate",
    trial_eur: 95,
    learn_eur: 450,
    master_eur: 2000,
    cert: "Operator safety certification + PWC license",
    cert_steps: "30-min balance flight → advanced spins → certified instructor training.",
    destinations: "Dubai (UAE), Goa (India), Cancún (Mexico), Pattaya (Thailand)",
    career: "Flyboard Instructor & Stunt Performer (€1,800–€4,000/month).",
  },
  {
    id: "shark-cage-diving",
    name: "Shark & Whale Diving",
    icon: "🦈",
    level: "Moderate",
    trial_eur: 140,
    learn_eur: 520,
    master_eur: 3500,
    cert: "PADI/SSI Open Water (for non-cage dives)",
    cert_steps: "Cage dives need no cert; open-water shark dives require scuba license.",
    destinations: "Gansbaai (South Africa), Oahu (Hawaii), Baja California (Mexico), Maldives",
    career: "Marine Guide, Underwater Cameraman (€2,000–€5,000/month).",
  },
  {
    id: "cliff-diving",
    name: "Cliff Diving & Coasteering",
    icon: "🌊",
    level: "Moderate → Thrill",
    trial_eur: 45,
    learn_eur: 280,
    master_eur: 1800,
    cert: "NCC Coasteering Guide · First Aid",
    cert_steps: "Guided low jumps → tide & rock-reading → lifeguard/guide certification.",
    destinations: "Pembrokeshire (UK), Algarve (Portugal), Mostar (Bosnia), Negril (Jamaica)",
    career: "Coasteering Guide, Safety Diver (€1,500–€3,200/month).",
  },
  {
    id: "kite-foiling",
    name: "Wing Foiling & Hydrofoiling",
    icon: "🪁",
    level: "Moderate → Pro",
    trial_eur: 90,
    learn_eur: 520,
    master_eur: 2600,
    cert: "IKO Wing Foil · RYA Wingsurfing",
    cert_steps: "Board balance & wing control → lifting onto foil → instructor course.",
    destinations: "Cabarete (Dominican Rep.), Tarifa (Spain), Lake Garda (Italy), Hood River (USA)",
    career: "Wing Foil Coach, Resort Watersports Lead (€1,800–€4,000/month).",
  },
  // --- SNOW & ICE ---
  {
    id: "snowboarding",
    name: "Snowboarding",
    icon: "🏂",
    level: "Beginner → Pro",
    trial_eur: 90,
    learn_eur: 580,
    master_eur: 4200,
    cert: "BASI · CASI · AASI · ISIA",
    cert_steps: "Beginner turns → park/carving → Level 1–3 Instructor exam.",
    destinations: "Niseko (Japan), Bansko (Bulgaria), Whistler (Canada), Val Thorens (France)",
    career: "Snowboard Instructor, Terrain Park Shaper (€2,000–€4,800/month seasonal).",
  },
  {
    id: "heliskiing",
    name: "Heli-Skiing & Backcountry Skiing",
    icon: "🚁",
    level: "Extreme",
    trial_eur: 650,
    learn_eur: 2500,
    master_eur: 11000,
    cert: "IFMGA / ACMG Ski Guide + Avalanche Safety (AIARE)",
    cert_steps: "Master off-piste powder → AIARE 1/2 avalanche certs → Pro Ski Guide training.",
    destinations: "Revelstoke (Canada), Gulmarg (India), Alaska (USA), Zermatt (Switzerland)",
    career: "Backcountry/Heli-Ski Guide, Avalanche Forecaster (€4,000–€8,500/month).",
  },
  {
    id: "ice-climbing",
    name: "Ice Climbing",
    icon: "🧊",
    level: "Moderate → Extreme",
    trial_eur: 110,
    learn_eur: 750,
    master_eur: 5500,
    cert: "AMGA · UIAA · BMC",
    cert_steps: "Learn crampons & ice axes → lead climbing & ice screws → Alpine Guide track.",
    destinations: "Ouray (USA), Banff (Canada), Cogne (Italy), Rjukan (Norway)",
    career: "Winter Mountain Guide, Ice Park Instructor (€2,500–€5,500/month).",
  },
  {
    id: "glacier-hiking",
    name: "Glacier Trekking & Ice Caving",
    icon: "🏔️",
    level: "Easy → Moderate",
    trial_eur: 85,
    learn_eur: 480,
    master_eur: 3600,
    cert: "AIMG · NZMGA · Glacier Guide Cert",
    cert_steps: "Guided walk → crevasse rescue course → certified glacier guide exam.",
    destinations: "Skaftafell (Iceland), Franz Josef (NZ), Chamonix (France), Patagonia (Argentina)",
    career: "Glacier Guide, Polar Expedition Crew (€2,200–€4,800/month).",
  },
  {
    id: "dog-sledding",
    name: "Dog Sledding (Mushing)",
    icon: "🐺",
    level: "Easy → Moderate",
    trial_eur: 130,
    learn_eur: 600,
    master_eur: 3000,
    cert: "Arctic Guide Safety & Animal Welfare Training",
    cert_steps: "Half-day ride → kennel apprentice season → licensed musher/guide.",
    destinations: "Tromsø (Norway), Lapland (Finland), Banff (Canada), Alaska (USA)",
    career: "Wilderness Mushing Guide, Winter Tour Leader (€1,800–€3,800/month).",
  },
  {
    id: "snowmobiling",
    name: "Snowmobiling",
    icon: "🛷",
    level: "Easy → Moderate",
    trial_eur: 110,
    learn_eur: 450,
    master_eur: 2200,
    cert: "Driver license + Avalanche safety for backcountry",
    cert_steps: "Guided safari → safety & terrain course → tour operator guide.",
    destinations: "Lapland (Finland), Svalbard (Norway), Yellowstone (USA), Whistler (Canada)",
    career: "Winter Safari Guide (€1,800–€3,600/month).",
  },
  // --- MOUNTAIN, LAND & EXPEDITIONS ---
  {
    id: "mountaineering",
    name: "High-Altitude Mountaineering",
    icon: "⛰️",
    level: "Moderate → Extreme",
    trial_eur: 250,
    learn_eur: 1400,
    master_eur: 12000,
    cert: "IFMGA · UIAA · NIM/HMI (India)",
    cert_steps: "Basic Mountaineering Course (BMC, ~28 days) → Advanced (AMC) → High-altitude climbs (6,000m–8,000m).",
    destinations: "Ladakh/Uttarakhand (India), Everest/Annapurna (Nepal), Mont Blanc (France), Kilimanjaro (Tanzania)",
    career: "Expedition Leader, High-Altitude Guide, Search & Rescue (€2,500–€7,500/month).",
  },
  {
    id: "via-ferrata",
    name: "Via Ferrata (Protected Cliff Routes)",
    icon: "🪜",
    level: "Easy → Moderate",
    trial_eur: 55,
    learn_eur: 300,
    master_eur: 1800,
    cert: "Guided gear intro / Alpine Club cert",
    cert_steps: "Learn lanyard clipping & helmet safety → move up difficulty grades K1–K6.",
    destinations: "Dolomites (Italy), Interlaken (Switzerland), Banff (Canada), Queenstown (NZ)",
    career: "Via Ferrata Guide, Alpine Club Leader (€1,800–€3,800/month).",
  },
  {
    id: "mountain-biking",
    name: "Mountain Biking (Downhill & Enduro)",
    icon: "🚵",
    level: "Easy → Thrill",
    trial_eur: 55,
    learn_eur: 360,
    master_eur: 2400,
    cert: "PMBIA · BICP · British Cycling MTB",
    cert_steps: "Trail skills & braking → jumps/drops → PMBIA Level 1–2 Instructor.",
    destinations: "Whistler (Canada), Queenstown (NZ), Morzine (France), Moab (USA), Manali (India)",
    career: "MTB Coach, Bike Park Guide, Trail Builder (€1,800–€4,200/month).",
  },
  {
    id: "caving",
    name: "Caving / Spelunking",
    icon: "🔦",
    level: "Moderate",
    trial_eur: 50,
    learn_eur: 340,
    master_eur: 2200,
    cert: "NSS · BCA Cave Leader",
    cert_steps: "Guided horizontal cave → vertical SRT rope skills → Cave Leader certification.",
    destinations: "Phong Nha (Vietnam), Meghalaya (India), Waitomo (NZ), Postojna (Slovenia)",
    career: "Caving Guide, Cave Rescue Volunteer, Geologist (€1,500–€3,500/month).",
  },
  {
    id: "trekking",
    name: "Multi-Day Trekking & Backpacking",
    icon: "🥾",
    level: "Easy → Moderate",
    trial_eur: 40,
    learn_eur: 250,
    master_eur: 1900,
    cert: "WFR (Wilderness First Responder) · Trek Leader",
    cert_steps: "Start with guided 3-day hikes → learn navigation, campcraft & altitude safety.",
    destinations: "Annapurna (Nepal), Torres del Paine (Chile), Inca Trail (Peru), Tour du Mont Blanc (Europe)",
    career: "Trek Leader, Eco-Tour Operator, Outdoor Photographer (€1,500–€4,000/month).",
  },
  {
    id: "horseback-riding",
    name: "Horseback Riding & Mountain Trails",
    icon: "🐎",
    level: "Easy → Moderate",
    trial_eur: 45,
    learn_eur: 380,
    master_eur: 2600,
    cert: "BHS · PATH Intl · Equestrian Guide",
    cert_steps: "Beginner trail → trotting/cantering → trail guide & equine care license.",
    destinations: "Mongolia, Patagonia (Argentina), Iceland, Cappadocia (Turkey), Rajasthan (India)",
    career: "Riding Instructor, Ranch/Trail Guide (€1,400–€3,400/month).",
  },
  {
    id: "desert-safari",
    name: "Desert Dune Bashing & Sandboarding",
    icon: "🏜️",
    level: "Easy → Moderate",
    trial_eur: 60,
    learn_eur: 350,
    master_eur: 1800,
    cert: "Off-road 4x4 Recovery & Desert Driving License",
    cert_steps: "Guided dune ride → tire-pressure & sand-driving clinic → licensed safari driver.",
    destinations: "Dubai (UAE), Jaisalmer (India), Huacachina (Peru), Sahara (Morocco)",
    career: "Desert Safari Driver, Camp Host (€1,600–€3,600/month).",
  },
  {
    id: "atv-offroad",
    name: "ATV, Quad Biking & 4x4 Overlanding",
    icon: "🚙",
    level: "Easy → Moderate",
    trial_eur: 65,
    learn_eur: 400,
    master_eur: 2400,
    cert: "Driver license + Off-road trail certification",
    cert_steps: "Intro trail ride → vehicle recovery & winch training → expedition guide.",
    destinations: "Moab (USA), Cappadocia (Turkey), Bali (Indonesia), Namib Desert (Namibia)",
    career: "Overland Expedition Guide, Off-Road Instructor (€1,800–€4,000/month).",
  },
  {
    id: "motorcycle-touring",
    name: "Adventure Motorcycle Touring",
    icon: "🏍️",
    level: "Moderate",
    trial_eur: 85,
    learn_eur: 550,
    master_eur: 3000,
    cert: "International Motorcycle License (IDP)",
    cert_steps: "Street riding license → off-road/adv bike course → tour guide & mechanic skills.",
    destinations: "Leh-Ladakh (India), Ha Giang Loop (Vietnam), Dolomites (Italy), Route 66 (USA)",
    career: "Moto Tour Guide, Mechanic, Moto Vlogger (€1,800–€4,500/month).",
  },
  {
    id: "wildlife-safari",
    name: "Wildlife & Jungle Safari",
    icon: "🦁",
    level: "Easy",
    trial_eur: 95,
    learn_eur: 850,
    master_eur: 4500,
    cert: "FGASA Field Guide (Africa) · Naturalist Cert",
    cert_steps: "Complete 6-month Ranger/Naturalist course → wildlife tracking & firearm/safety exam.",
    destinations: "Serengeti (Tanzania), Maasai Mara (Kenya), Jim Corbett/Ranthambore (India), Kruger (South Africa)",
    career: "Safari Ranger, Wildlife Naturalist, Conservation Guide (€1,800–€4,500/month).",
  },
  {
    id: "volcano-trekking",
    name: "Volcano Trekking & Lava Viewing",
    icon: "🌋",
    level: "Moderate",
    trial_eur: 65,
    learn_eur: 420,
    master_eur: 2500,
    cert: "Licensed Local Volcano Guide + First Aid",
    cert_steps: "Sunrise ascent with local guide → learn gas/terrain safety.",
    destinations: "Mount Batur (Bali), Acatenango (Guatemala), Etna (Italy), Arenal (Costa Rica)",
    career: "Volcano Guide, Adventure Photographer (€1,400–€3,200/month).",
  },
  {
    id: "slacklining",
    name: "Slacklining & Highlining",
    icon: "🤸",
    level: "Moderate → Extreme",
    trial_eur: 30,
    learn_eur: 240,
    master_eur: 1600,
    cert: "ISA (International Slackline Association)",
    cert_steps: "Low park lines → waterlines → harness & rigging safety for highlines.",
    destinations: "Yosemite (USA), Moab (USA), Monte Piana (Italy), Florianópolis (Brazil)",
    career: "Rigging Specialist, Performer, Coach (€1,500–€3,500/month).",
  },
  {
    id: "camping-stargazing",
    name: "Wild Camping, Bushcraft & Stargazing",
    icon: "🌌",
    level: "Easy → Moderate",
    trial_eur: 30,
    learn_eur: 220,
    master_eur: 1500,
    cert: "Leave No Trace · Wilderness First Aid · Bushcraft",
    cert_steps: "Learn shelter, fire safety, water purification & astronomy basics.",
    destinations: "Atacama Desert (Chile), Spiti Valley (India), Aoraki (NZ), Joshua Tree (USA)",
    career: "Survival Instructor, Astro-Tourism Guide (€1,500–€3,500/month).",
  },
  {
    id: "archery",
    name: "Outdoor Archery & Field Shooting",
    icon: "🏹",
    level: "Easy",
    trial_eur: 25,
    learn_eur: 220,
    master_eur: 1500,
    cert: "World Archery · USA Archery Instructor",
    cert_steps: "Safety intro → form coaching → Level 1–2 Instructor cert.",
    destinations: "Bhutan, Scotland (UK), Kyoto (Japan), Colorado (USA)",
    career: "Archery Coach, Resort Activity Lead (€1,400–€3,000/month).",
  },
  {
    id: "parkour",
    name: "Parkour & Urban Freerunning",
    icon: "🏃",
    level: "Moderate",
    trial_eur: 25,
    learn_eur: 260,
    master_eur: 1800,
    cert: "ADAPT · World Freerunning Parkour Fed.",
    cert_steps: "Landing & vault fundamentals → flow lines → ADAPT Level 1 Coach.",
    destinations: "Paris/Lisses (France), London (UK), Tokyo (Japan), Santorini (Greece)",
    career: "Parkour Coach, Stunt Performer (€1,600–€4,500/month).",
  },
  {
    id: "aurora-hunting",
    name: "Northern Lights (Aurora) Expeditions",
    icon: "🌠",
    level: "Easy",
    trial_eur: 110,
    learn_eur: 450,
    master_eur: 2200,
    cert: "Winter Driver Safety + Night Photography",
    cert_steps: "Learn solar KP index forecasting, cold-weather safety & long-exposure camera skills.",
    destinations: "Tromsø (Norway), Rovaniemi (Finland), Reykjavik (Iceland), Yellowknife (Canada)",
    career: "Aurora Guide, Night Photographer (€2,000–€4,500/month seasonal).",
  },
  {
    id: "whale-watching",
    name: "Whale Watching & Marine Expeditions",
    icon: "🐋",
    level: "Easy",
    trial_eur: 65,
    learn_eur: 480,
    master_eur: 3200,
    cert: "Marine Naturalist / Boat Crew License (STCW)",
    cert_steps: "Complete STCW basic safety → whale conservation & marine biology guiding.",
    destinations: "Húsavík (Iceland), Mirissa (Sri Lanka), Hermanus (South Africa), Kaikōura (NZ)",
    career: "Marine Guide, Expedition Naturalist (€1,800–€4,200/month).",
  },
  {
    id: "polar-plunge",
    name: "Ice Swimming & Polar Plunge",
    icon: "🥶",
    level: "Moderate",
    trial_eur: 20,
    learn_eur: 180,
    master_eur: 1200,
    cert: "IISA Safety & Breathwork Coaching",
    cert_steps: "Cold showers → short supervised dips → sauna recovery & safety certification.",
    destinations: "Helsinki (Finland), Tromsø (Norway), Antarctica, Lake Baikal",
    career: "Cold-Exposure Coach, Wellness Retreat Host (€1,600–€3,800/month).",
  },
];

function fmtMoney(eurAmount, currency) {
  const fx = FX_RATES_FROM_EUR[currency] || FX_RATES_FROM_EUR.EUR;
  const val = Math.round(eurAmount * fx.rate);
  return `${fx.symbol}${val.toLocaleString()}`;
}

function buildCustomAdventure(query) {
  const name = query.trim().replace(/\b\w/g, (c) => c.toUpperCase());
  const q = query.trim().toLowerCase();
  const isAir = /fly|glide|wing|balloon|heli|jump|sky|air/.test(q);
  const isWater = /dive|swim|surf|sail|kayak|boat|wake|paddle|snorkel|raft|water|jet/.test(q);
  const isSnow = /ski|snow|ice|glacier|polar|sled/.test(q);
  const trial_eur = isAir ? 150 : isSnow ? 110 : isWater ? 65 : 55;
  const learn_eur = isAir ? 1200 : isSnow ? 700 : isWater ? 420 : 380;
  const master_eur = isAir ? 6500 : isSnow ? 4200 : isWater ? 2800 : 2500;
  const destinations = isAir
    ? "Interlaken (Switzerland), Queenstown (NZ), Bir Billing (India), Cappadocia (Turkey)"
    : isSnow
    ? "Chamonix (France), Niseko (Japan), Gulmarg (India), Bansko (Bulgaria)"
    : isWater
    ? "Bali (Indonesia), Koh Tao (Thailand), Goa/Andamans (India), Algarve (Portugal)"
    : "Chamonix (France), Queenstown (NZ), Rishikesh (India), Moab (USA)";
  const cert = isAir
    ? "National Aviation / Sport Federation license + Tandem rating"
    : isWater
    ? "PADI / SSI / ISA / RYA recognized safety & coaching license"
    : isSnow
    ? "BASI / PSIA / CSIA / National Mountain School"
    : "UIAA / Local Outdoor Guide Association + Wilderness First Aid";
  return {
    id: `custom-${q.replace(/[^a-z0-9]+/g, "-")}`,
    name,
    icon: isAir ? "🪂" : isSnow ? "❄️" : isWater ? "🌊" : "🧭",
    level: "Custom Recommendation",
    trial_eur,
    learn_eur,
    master_eur,
    cert,
    cert_steps: `Start with a guided trial session → complete beginner safety course → log supervised hours → earn official instructor/guide certification for ${name}.`,
    destinations,
    career: `Certified ${name} Guide, Instructor, Tour Operator, or Content Creator (income varies by season & region).`,
    isCustom: true,
  };
}

function loadPreferredAdvs() {
  try { return JSON.parse(localStorage.getItem("tp_preferred_advs") || "[]"); }
  catch { return []; }
}

function savePreferredAdvs(list) {
  try { localStorage.setItem("tp_preferred_advs", JSON.stringify(list)); }
  catch {}
}

function loadAuthUser() {
  try { return JSON.parse(localStorage.getItem("tp_auth_user") || "null"); }
  catch { return null; }
}
function saveAuthUser(u) {
  try {
    if (u) localStorage.setItem("tp_auth_user", JSON.stringify(u));
    else localStorage.removeItem("tp_auth_user");
  } catch {}
}
function loadAuthUsersDb() {
  try { return JSON.parse(localStorage.getItem("tp_auth_users_db") || "{}"); }
  catch { return {}; }
}
function saveAuthUsersDb(db) {
  try { localStorage.setItem("tp_auth_users_db", JSON.stringify(db)); }
  catch {}
}
async function hashPassword(pw) {
  try {
    const data = new TextEncoder().encode("trippilot:" + pw);
    const buf = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, "0")).join("");
  } catch {
    return btoa(pw);
  }
}

const state = {
  view: "home", // home | create | adventure | trip
  authUser: loadAuthUser(),
  authModalOpen: false,
  authTab: "signin", // signin | signup
  advBudget: 500,
  advCurrency: "EUR",
  advFilter: "all", // all | affordable | preferred
  advSearch: "",
  advPreferredIds: loadPreferredAdvs(),
  advCustomCatalog: [],
  advSelectedId: null,
  planType: "country", // country | worldwide
  currentTrip: null,
  selectedDay: 1,
  tripSubtab: "route", // route | flights | budget
  showAllDaysOnMap: true,
  showAddStopForm: false,
  detailDayNumber: null,
  detailWeather: null,
  detailCompare: null,
  geoQuery: "",
  geoResults: [],
  countryForm: {
    country: "India",
    start_city: "",
    duration_value: 2,
    duration_unit: "months", // days | months | years
    transport_mode: "car",
    departure_date: "2027-01-15",
    travellers: 1,
  },
  worldForm: {
    origin: "New Delhi",
    departure_date: "2027-01-15",
    transport_mode: "flight",
    travellers: 1,
    budget_per_person: 1200,
    destinations: [
      { city: "Paris", country: "France", lat: 48.8566, lon: 2.3522, days: 3 },
      { city: "Zurich", country: "Switzerland", lat: 47.3769, lon: 8.5417, days: 2 },
    ],
  },
};

function toast(msg) {
  const el = document.getElementById("toast");
  if (!el) return;
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(window.__tpToast);
  window.__tpToast = setTimeout(() => el.classList.remove("show"), 2500);
}

async function apiGet(path) {
  const r = await fetch(path);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

async function apiPost(path, body) {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

async function apiDelete(path) {
  const r = await fetch(path, { method: "DELETE" });
  return r.json();
}

function setNav(view) {
  document.querySelectorAll("[data-nav]").forEach((b) => b.classList.toggle("active", b.dataset.nav === view));
}

async function navigate(view) {
  if (view !== "trip") destroyMap();
  state.view = view;
  setNav(view);
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (view === "trip" && !state.currentTrip) {
    await runFlexibleTrip({
      country: "India",
      start_city: "New Delhi",
      duration_value: 2,
      duration_unit: "months",
      transport_mode: "car",
      travellers: 1,
    });
    return;
  }
  render();
}

async function runFlexibleTrip(payload) {
  toast(`Building your ${payload.country} route...`);
  try {
    const trip = await apiPost("/api/trips/flexible", payload);
    state.currentTrip = trip;
    state.selectedDay = 1;
    state.tripSubtab = "route";
    state.showAllDaysOnMap = true;
    state.view = "trip";
    setNav("trip");
    render();
    toast(`Route ready! Start from ${trip.origin}`);
  } catch {
    toast("Could not build route — please try again");
  }
}

async function loadDemoEurope() {
  try {
    const trip = await apiGet("/api/trips/demo-eu6");
    state.currentTrip = trip;
    state.selectedDay = 1;
    state.tripSubtab = "route";
    state.showAllDaysOnMap = true;
    state.view = "trip";
    setNav("trip");
    render();
  } catch {
    toast("Could not load trip");
  }
}

// ---------- VIEWS ----------

function renderHome() {
  return `
    <div class="container">
      <section class="hero">
        <div>
          <div class="hero-eyebrow">Simple · Flexible · Any Country</div>
          <h1>Where do you want to start?</h1>
          <p>Plan any trip across <strong>any country or worldwide</strong> for <strong>days, months, or years</strong>. We order your stops automatically and let you add flights or edit anything freely.</p>
          <div class="hero-actions">
            <button class="btn btn-white" id="btn-home-plan">Plan a Trip</button>
            <button class="btn btn-glass" id="btn-home-sample">Explore a Sample Route</button>
          </div>
        </div>
        <div class="hero-stats">
          <div class="hero-stat-row"><span>Countries</span><strong>Any country worldwide</strong></div>
          <div class="hero-stat-row"><span>Trip length</span><strong>Days · Months · Years</strong></div>
          <div class="hero-stat-row"><span>Travel by</span><strong>Car · Train · Flight · Bike</strong></div>
          <div class="hero-stat-row"><span>Edit freely</span><strong>Add stops & flights</strong></div>
        </div>
      </section>

      <div class="section-head">
        <div>
          <h2>Quick start examples</h2>
          <p>Tap any country to see an ordered route — or pick your own in Plan Trip</p>
        </div>
      </div>

      <section class="mode-grid">
        <button class="mode-card" data-quick-country="India|New Delhi|2|months|car">
          <div class="mode-icon">🇮🇳</div>
          <h3>India (2 Months)</h3>
          <p>Every state & hub starting from New Delhi in shortest order.</p>
        </button>
        <button class="mode-card" data-quick-country="Japan|Tokyo|14|days|train">
          <div class="mode-icon">🇯🇵</div>
          <h3>Japan (14 Days)</h3>
          <p>Tokyo, Hakone, Kyoto, Osaka, Hiroshima, Sapporo & Okinawa.</p>
        </button>
        <button class="mode-card" data-quick-country="United States|New York|1|months|car">
          <div class="mode-icon">🇺🇸</div>
          <h3>USA (1 Month)</h3>
          <p>Coast-to-coast route from New York to LA, SF & Seattle.</p>
        </button>
        <button class="mode-card" data-quick-country="France|Paris|10|days|train">
          <div class="mode-icon">🇫🇷</div>
          <h3>France (10 Days)</h3>
          <p>Paris, Normandy, Loire, Bordeaux, Lyon, Alps & Riviera.</p>
        </button>
      </section>
    </div>
  `;
}

function renderPlanTrip() {
  const cf = state.countryForm;
  const wf = state.worldForm;

  const geoResultsHtml = state.geoResults.length
    ? `<div class="geo-results">
        ${state.geoResults
          .map(
            (g, i) => `<button type="button" class="geo-item" data-geo-pick="${i}">
              <span><strong>${g.name}</strong>, ${g.country}</span>
              <span style="font-size:0.78rem;color:#0d7a5f;font-weight:700;">+ Add</span>
            </button>`
          )
          .join("")}
      </div>`
    : "";

  const countryRec = getCountryTimeRec(cf.country);

  const countryFormHtml = `
    <form id="form-country" class="card" style="max-width:720px;margin:0 auto;">
      <div class="row-2">
        <div class="field">
          <label>1. Which country?</label>
          <input class="input" id="cf-country" list="country-list" value="${cf.country}" placeholder="e.g. India, Japan, USA, Italy..." required />
          <datalist id="country-list">
            ${POPULAR_COUNTRIES.map((c) => `<option value="${c}"></option>`).join("")}
          </datalist>
        </div>
        <div class="field">
          <label>Starting city (optional)</label>
          <input class="input" id="cf-start" value="${cf.start_city}" placeholder="e.g. Mumbai, Tokyo, London" />
        </div>
      </div>

      <div id="country-rec-box" style="background:var(--primary-soft);border:1px solid #bbf7d0;border-radius:12px;padding:12px 14px;margin:-6px 0 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
        <div style="font-size:0.86rem;color:#065f46;">
          <strong>Recommended full trip for ${cf.country || "this country"}: ${countryRec.label}</strong>
          <div style="font-size:0.8rem;opacity:0.9;margin-top:2px;">${countryRec.reason}</div>
        </div>
        <button type="button" class="btn btn-primary btn-sm" id="btn-use-rec">Use ${countryRec.val} ${countryRec.unit}</button>
      </div>

      <div class="field">
        <label>2. How long is your trip?</label>
        <div class="row-2">
          <input class="input" id="cf-dur-val" type="number" min="1" max="365" value="${cf.duration_value}" required />
          <div class="segmented" style="width:100%;justify-content:space-between;">
            ${["days", "months", "years"]
              .map(
                (u) => `<button type="button" class="seg-btn ${cf.duration_unit === u ? "active" : ""}" data-cf-unit="${u}" style="flex:1;">${u[0].toUpperCase() + u.slice(1)}</button>`
              )
              .join("")}
          </div>
        </div>
      </div>

      <div class="field">
        <label>3. How do you want to travel?</label>
        <div class="chips">
          ${TRANSPORT_MODES.map(
            (m) => `<button type="button" class="chip ${cf.transport_mode === m.id ? "active" : ""}" data-cf-mode="${m.id}">${m.label}</button>`
          ).join("")}
        </div>
      </div>

      <div class="row-2">
        <div class="field">
          <label>4. Start date</label>
          <input class="input" type="date" id="cf-date" value="${cf.departure_date}" />
        </div>
        <div class="field">
          <label>Travellers</label>
          <input class="input" type="number" id="cf-travellers" min="1" max="15" value="${cf.travellers}" />
        </div>
      </div>

      <button type="submit" class="btn btn-primary" style="width:100%;font-size:1rem;padding:13px;">Build My Route →</button>
    </form>
  `;

  const worldFormHtml = `
    <form id="form-world" class="card" style="max-width:720px;margin:0 auto;">
      <div class="row-2">
        <div class="field">
          <label>1. Starting city</label>
          <input class="input" id="wf-origin" value="${wf.origin}" placeholder="e.g. New Delhi, Mumbai, London" required />
        </div>
        <div class="field">
          <label>Start date</label>
          <input class="input" type="date" id="wf-date" value="${wf.departure_date}" />
        </div>
      </div>

      <div class="field">
        <label>2. Destinations (add ANY city or country in the world)</label>
        ${wf.destinations
          .map(
            (d, idx) => `
            <div class="dest-item-row">
              <div><strong>${d.city}</strong>${d.country ? ` <span style="color:#64748b;font-size:0.82rem;">${d.country}</span>` : ""}</div>
              <div class="stepper">
                <button type="button" data-wd-dec="${idx}">−</button>
                <span>${d.days}d</span>
                <button type="button" data-wd-inc="${idx}">+</button>
              </div>
              <button type="button" class="btn-ghost" data-wd-rem="${idx}">✕</button>
            </div>`
          )
          .join("")}
        <div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap;">
          <input class="input" id="inp-geo" value="${state.geoQuery}" placeholder="Type ANY city or country (Tokyo, India, Bali, USA, Paris...)" style="flex:1;min-width:200px;" />
          <button type="button" class="btn btn-soft btn-sm" id="btn-geo">Search</button>
          <button type="button" class="btn btn-outline btn-sm" id="btn-geo-direct">+ Add directly</button>
        </div>
        <div class="chips" style="margin-top:8px;">
          ${["India", "Japan", "France", "Thailand", "United States", "Dubai", "London", "Italy"]
            .map((name) => `<button type="button" class="chip" data-quick-add-dest="${name}">+ ${name}</button>`)
            .join("")}
        </div>
        ${geoResultsHtml}
      </div>

      <div class="field">
        <label>3. Travel mode</label>
        <div class="chips">
          ${TRANSPORT_MODES.map(
            (m) => `<button type="button" class="chip ${wf.transport_mode === m.id ? "active" : ""}" data-wf-mode="${m.id}">${m.label}</button>`
          ).join("")}
        </div>
      </div>

      <div class="row-2">
        <div class="field">
          <label>Budget per person (€)</label>
          <input class="input" type="number" id="wf-budget" value="${wf.budget_per_person}" min="50" step="50" />
        </div>
        <div class="field">
          <label>Travellers</label>
          <input class="input" type="number" id="wf-travellers" value="${wf.travellers}" min="1" max="15" />
        </div>
      </div>

      <button type="submit" class="btn btn-primary" style="width:100%;font-size:1rem;padding:13px;">Build My Worldwide Route →</button>
    </form>
  `;

  return `
    <div class="container">
      <div style="text-align:center;margin-bottom:20px;">
        <h1 style="margin:0 0 6px;font-size:1.9rem;">Plan your trip</h1>
        <p style="margin:0 0 16px;color:#64748b;">Any country, any duration — days, months, or years.</p>
        <div class="segmented">
          <button type="button" class="seg-btn ${state.planType === "country" ? "active" : ""}" data-ptype="country">Explore a Country</button>
          <button type="button" class="seg-btn ${state.planType === "worldwide" ? "active" : ""}" data-ptype="worldwide">Custom Multi-City / Flights</button>
        </div>
      </div>

      ${state.planType === "country" ? countryFormHtml : worldFormHtml}
    </div>
  `;
}

const COUNTRY_ADVENTURES = {
  india: [
    { name: "Himalayan Valley Trek & Camping", time: "Morning · 4–6 hrs", tip: "Best in clear morning light; carry warm layers." },
    { name: "Desert Camel Safari & Sunset Camp", time: "04:00 PM – 08:30 PM", tip: "Beat midday heat and catch stargazing." },
    { name: "River Rafting / Backwater Kayaking", time: "08:00 AM – 11:30 AM", tip: "Book licensed local guides early." },
    { name: "Street Food & Spice Market Walk", time: "06:00 PM – 08:30 PM", tip: "Go with a local host for authentic hidden stalls." },
  ],
  japan: [
    { name: "Mt. Fuji Viewpoint Sunrise Hike", time: "05:30 AM – 10:00 AM", tip: "Clearest mountain views before 9 AM." },
    { name: "Traditional Onsen Hot Spring Soak", time: "05:00 PM – 07:00 PM", tip: "Ideal after a long walking day." },
    { name: "Ramen & Matcha Tea Workshop", time: "12:00 PM – 02:30 PM", tip: "Reserve small-group slots ahead." },
    { name: "Lantern Alley & Night Izakaya Crawl", time: "07:00 PM – 09:30 PM", tip: "Explore tiny side-street eateries." },
  ],
  "united states": [
    { name: "National Park Rim / Canyon Hike", time: "06:30 AM – 11:00 AM", tip: "Start early for cool weather and parking." },
    { name: "Scenic Coastal Road Drive", time: "09:00 AM – 04:00 PM", tip: "Stop at overlooks for golden-hour photos." },
    { name: "Kayaking / Wildlife Boat Tour", time: "08:30 AM – 11:30 AM", tip: "Calmest water and active wildlife in the morning." },
    { name: "Stargazing & Campfire Night", time: "08:30 PM – 10:30 PM", tip: "Best in dark-sky areas away from city lights." },
  ],
  france: [
    { name: "Alpine Cable Car & Ridge Walk", time: "08:00 AM – 12:30 PM", tip: "Take the first lift for crisp mountain views." },
    { name: "River Cruise at Sunset", time: "06:30 PM – 08:00 PM", tip: "Watch city landmarks light up at dusk." },
    { name: "Bakery / Pastry Making Class", time: "10:00 AM – 12:30 PM", tip: "Learn classic croissants from a local chef." },
    { name: "Countryside E-Bike & Vineyard Loop", time: "02:00 PM – 05:30 PM", tip: "Easy scenic pace between villages." },
  ],
  italy: [
    { name: "Hands-on Pizza & Pasta Cooking Class", time: "11:00 AM – 02:00 PM", tip: "Great indoor experience on warm or rainy days." },
    { name: "Coastal Boat Tour & Cliff Swim", time: "09:00 AM – 01:00 PM", tip: "Early boats avoid peak afternoon crowds." },
    { name: "Rooftop / Hilltop Sunset Aperitivo", time: "06:00 PM – 08:00 PM", tip: "Best golden-hour views over rooftops." },
    { name: "Evening Piazza & Gelato Walk", time: "07:30 PM – 09:30 PM", tip: "Join the local evening stroll." },
  ],
  thailand: [
    { name: "Island Hopping & Snorkeling Trip", time: "07:30 AM – 02:30 PM", tip: "Morning departures reach bays before crowds." },
    { name: "Thai Street Food & Night Market Tour", time: "06:00 PM – 09:00 PM", tip: "Sample curries, mango sticky rice & shakes." },
    { name: "Jungle Zipline / Ethical Sanctuary", time: "08:30 AM – 01:00 PM", tip: "Cooler temperatures under forest canopy." },
    { name: "Traditional Muay Thai Evening Match", time: "08:00 PM – 10:00 PM", tip: "Authentic energetic local experience." },
  ],
  australia: [
    { name: "Reef Snorkeling / Diving Expedition", time: "07:30 AM – 03:00 PM", tip: "Calmest visibility in the morning." },
    { name: "Coastal Cliff Walk & Surf Lesson", time: "08:00 AM – 11:30 AM", tip: "Beginner-friendly waves early in the day." },
    { name: "Outback Sunrise & Wildlife Safari", time: "05:30 AM – 09:00 AM", tip: "Best light for photography and cool air." },
  ],
};

function getCountryAdventures(country) {
  const k = (country || "").trim().toLowerCase();
  const countryList = COUNTRY_ADVENTURES[k] || [];
  const universalExtras = [
    { name: "Paragliding / Aerial View Flight", time: "Morning · 1–2 hrs", tip: "Calm morning winds offer the smoothest flight.", level: "Thrill" },
    { name: "Guided Rock Climbing / Via Ferrata", time: "08:00 AM – 12:00 PM", tip: "Certified local instructors & safety gear included.", level: "Moderate" },
    { name: "ATV / Off-Road Trail Safari", time: "03:00 PM – 05:30 PM", tip: "Great dusty-trail fun before sunset.", level: "Moderate" },
    { name: "Bungee / Giant Swing Experience", time: "10:00 AM – 01:00 PM", tip: "Book licensed adventure parks in advance.", level: "Thrill" },
    { name: "Sunrise Cycling & Hidden Trails", time: "06:30 AM – 09:30 AM", tip: "Cool air and quiet scenic backroads.", level: "Easy" },
  ];
  if (countryList.length) return [...countryList.map((a) => ({ level: "Moderate", ...a })), ...universalExtras.slice(0, 3)];
  return [
    { name: "Guided Sunrise Hike / Viewpoint", time: "06:30 AM – 09:30 AM", tip: "Quiet trails and best morning light.", level: "Easy" },
    { name: "Local Cooking & Food Market Tour", time: "11:00 AM – 02:00 PM", tip: "Taste authentic regional dishes.", level: "Easy" },
    { name: "Bike, Kayak or Boat Excursion", time: "02:30 PM – 05:30 PM", tip: "Active way to see the area beyond main streets.", level: "Moderate" },
    ...universalExtras,
  ];
}

function buildDailySchedule(city, todoList, stayDays) {
  const shown = Math.min(stayDays, 7);
  const days = [];
  for (let i = 0; i < shown; i++) {
    const main = todoList[i % todoList.length] || `Explore ${city} highlights`;
    const alt = todoList[(i + 1) % todoList.length] || "Local neighborhood cafés & hidden streets";
    days.push({
      label: `Day ${i + 1}`,
      morning: i === 0 ? `08:30 AM — Arrive & explore ${main} (quietest window)` : `08:30 AM — ${main}`,
      midday: `12:30 PM — Local lunch & shaded/indoor rest break`,
      afternoon: i % 2 === 0 ? `02:30 PM — ${alt}` : `02:30 PM — Adventure / local experience or museum`,
      evening: `06:00 PM — Sunset viewpoint, dinner & relaxed walk`,
    });
  }
  return { days, extra: stayDays > 7 ? stayDays - 7 : 0 };
}

function getRecommendedStay(city, allocLabel) {
  const c = (city || "").toLowerCase();
  const bigHubs = ["tokyo", "new york", "paris", "london", "new delhi", "mumbai", "bangkok", "rome", "los angeles", "sydney", "kolkata", "bengaluru", "chennai", "hyderabad", "berlin", "madrid", "barcelona", "osaka"];
  const mediumHubs = ["kyoto", "milan", "florence", "venice", "san francisco", "chicago", "miami", "seattle", "jaipur", "kochi", "goa", "panaji", "edinburgh", "melbourne", "munich", "chiang mai", "hiroshima", "sapporo", "naples", "seville", "granada", "lyon", "nice", "bordeaux", "gangtok", "shimla", "shillong", "amritsar", "ahmedabad", "bhopal", "guwahati"];
  if (bigHubs.some((h) => c.includes(h))) {
    return { days: "3–4 days", perDay: "6–7 hrs/day", perPlace: "2–3 hrs per main sight" };
  }
  if (mediumHubs.some((h) => c.includes(h))) {
    return { days: "2–3 days", perDay: "5–6 hrs/day", perPlace: "1.5–2.5 hrs per main sight" };
  }
  return { days: "1–2 days", perDay: "4–5 hrs/day", perPlace: "1–2 hrs per main sight" };
}

function renderRouteTab(trip) {
  const daysHtml = trip.days
    .map((day, i) => {
      const mainStop = day.stops.find((s) => s.kind === "attraction");
      const transfer = day.stops.find((s) => s.kind === "transfer_city");
      const customStops = day.stops.filter((s) => s.kind !== "transfer_city" && s !== mainStop);
      const todoList = (mainStop?.attraction?.description || day.summary || "")
        .split("•")
        .map((x) => x.trim())
        .filter(Boolean);
      const whyText = mainStop?.ai_reason || "";
      const stayLabel = mainStop?.attraction?.category || `Day ${day.day_number}`;
      const rec = getRecommendedStay(day.city, stayLabel);

      const nextDay = i < trip.days.length - 1 ? trip.days[i + 1] : null;
      const nextTransfer = nextDay?.stops?.find((s) => s.kind === "transfer_city");
      const nextDurTxt = nextTransfer
        ? (nextTransfer.duration_minutes >= 60
            ? `${Math.floor(nextTransfer.duration_minutes / 60)}h ${String(nextTransfer.duration_minutes % 60).padStart(2, "0")}m`
            : `${nextTransfer.duration_minutes}m`)
        : "";
      const nextDistTxt = nextDay && nextDay.total_distance_km > 0 ? `${nextDay.total_distance_km.toFixed(0)} km` : "";

      return `
        <article class="stop-card clickable ${mainStop?.completed ? "completed" : ""}" data-open-detail="${day.day_number}">
          <div class="stop-top">
            <div class="stop-title-row">
              <button type="button" class="stop-num" data-focus-day="${day.day_number}" title="Show on map">${day.day_number}</button>
              <div>
                <h4 class="stop-title">${i === 0 ? `START: ${day.city}` : day.city} <span style="font-size:0.74rem;font-weight:600;color:#0d7a5f;margin-left:6px;">View full details →</span></h4>
                <div class="stop-time">${stayLabel} · ${day.date}${day.total_distance_km > 0 ? ` · ${day.total_distance_km.toFixed(0)} km` : ""}</div>
                <div style="margin-top:4px;display:flex;flex-wrap:wrap;gap:6px;">
                  <span class="pill pill-green" style="font-size:0.72rem;padding:2px 8px;">Recommended: ${rec.days}</span>
                  <span class="pill pill-blue" style="font-size:0.72rem;padding:2px 8px;">Time: ${rec.perDay} (${rec.perPlace})</span>
                </div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <div class="stepper" title="Adjust days at this stop">
                <button type="button" data-adj-day="${day.day_number}" data-adj-delta="-1">−</button>
                <span style="font-size:0.75rem;">days</span>
                <button type="button" data-adj-day="${day.day_number}" data-adj-delta="1">+</button>
              </div>
              ${
                mainStop
                  ? `<label style="display:flex;align-items:center;gap:4px;font-size:0.78rem;color:#64748b;cursor:pointer;">
                      <input type="checkbox" data-done-day="${day.day_number}" data-done-stop="${mainStop.stop_id}" ${mainStop.completed ? "checked" : ""} /> Done
                    </label>`
                  : ""
              }
            </div>
          </div>

          ${
            transfer
              ? `<div class="stop-ai" style="margin-top:10px;background:#eff6ff;color:#1e3a8a;border:1px solid #dbeafe;">
                  <strong>How to reach:</strong> ${transfer.title}<br/>
                  <span style="font-size:0.79rem;color:#1e40af;"><strong>If bus/train unavailable:</strong> ${transfer.ai_reason}</span>
                </div>`
              : ""
          }

          ${
            todoList.length
              ? `<div style="margin-top:10px;">
                  <div style="font-size:0.76rem;font-weight:700;text-transform:uppercase;color:#64748b;margin-bottom:4px;">What to do here</div>
                  <ul style="margin:0;padding-left:18px;font-size:0.84rem;color:#334155;line-height:1.5;">
                    ${todoList.map((item) => `<li>${item}</li>`).join("")}
                  </ul>
                </div>`
              : ""
          }

          ${
            whyText
              ? `<div class="stop-ai" style="margin-top:8px;"><strong>Why this many days:</strong> ${whyText}</div>`
              : ""
          }

          ${
            customStops.length
              ? `<div class="alt-list">
                  ${customStops
                    .map(
                      (cs) => `<div style="display:flex;justify-content:space-between;align-items:center;padding:3px 0;">
                        <span><strong>${cs.start_time}</strong> ${cs.title}</span>
                        <button type="button" class="btn-ghost" data-del-stop="${cs.stop_id}" style="padding:0 6px;">✕</button>
                      </div>`
                    )
                    .join("")}
                </div>`
              : ""
          }
          ${
            nextDay
              ? `<div style="margin-top:10px;padding-top:8px;border-top:1px dashed var(--border);display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;font-size:0.8rem;color:#334155;">
                  <span><strong>Next destination:</strong> ${nextDay.city}${nextDistTxt ? ` · ${nextDistTxt}` : ""}${nextDurTxt ? ` · <strong>${nextDurTxt} travel</strong>` : ""}</span>
                  <button type="button" class="btn btn-soft btn-sm" data-open-detail="${nextDay.day_number}" style="padding:4px 10px;font-size:0.75rem;">Go to ${nextDay.city} →</button>
                </div>`
              : ""
          }
        </article>`;
    })
    .join("");

  return `
    <div class="trip-split">
      <div>
        <div class="card" style="margin-bottom:14px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
          <div>
            <strong>${trip.days.length} stops in order</strong>
            <div style="font-size:0.82rem;color:#64748b;">Start at #1 (${trip.origin}) and follow the numbered route</div>
          </div>
          <button type="button" class="btn btn-soft btn-sm" id="btn-toggle-add">${state.showAddStopForm ? "Close" : "+ Add stop"}</button>
        </div>

        ${
          state.showAddStopForm
            ? `<form id="form-add-stop" class="inline-panel">
                <div class="row-2" style="margin-bottom:8px;">
                  <input class="input" id="cs-title" placeholder="Stop or activity name" required />
                  <select class="select" id="cs-day">
                    ${trip.days.map((d) => `<option value="${d.day_number}">Day ${d.day_number} (${d.city})</option>`).join("")}
                  </select>
                </div>
                <div class="row-2" style="margin-bottom:8px;">
                  <input class="input" id="cs-time" type="time" value="14:00" />
                  <input class="input" id="cs-cost" type="number" min="0" value="0" placeholder="Cost (€)" />
                </div>
                <button type="submit" class="btn btn-primary btn-sm">Add to Trip</button>
              </form>`
            : ""
        }

        <div class="timeline" style="max-height:580px;overflow-y:auto;padding-right:4px;">
          ${daysHtml}
        </div>
      </div>

      <aside class="card map-sticky" style="padding:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
          <strong>Route map</strong>
          <button type="button" class="btn btn-soft btn-sm" id="btn-map-mode">${state.showAllDaysOnMap ? `Zoom Day ${state.selectedDay}` : "Show full route"}</button>
        </div>
        <div id="trip-map"></div>
      </aside>
    </div>
  `;
}

function renderFlightsTab(trip) {
  const flights = trip.flights || [];
  return `
    <div class="trip-split">
      <div>
        <h3 style="margin:0 0 12px;">Flights (${flights.length})</h3>
        ${
          flights.length
            ? flights
                .map(
                  (fl) => `
                  <div class="flight-card">
                    <div>
                      <strong>${fl.origin} → ${fl.destination}</strong>
                      <div style="font-size:0.82rem;color:#64748b;">${fl.airline}${fl.flight_number ? ` · ${fl.flight_number}` : ""} · ${fl.departure_date}</div>
                    </div>
                    <div style="display:flex;align-items:center;gap:10px;">
                      <strong>€${Number(fl.price_eur).toFixed(0)}</strong>
                      <button type="button" class="btn btn-outline btn-sm" data-del-flight="${fl.flight_id}">Remove</button>
                    </div>
                  </div>`
                )
                .join("")
            : `<div class="card"><p style="margin:0;color:#64748b;">No flights added yet. Add one on the right if you are flying any leg.</p></div>`
        }
      </div>

      <form id="form-add-flight" class="card">
        <h3 style="margin:0 0 12px;">+ Add your own flight</h3>
        <div class="row-2">
          <div class="field"><label>From</label><input class="input" id="fl-origin" value="${trip.origin}" required /></div>
          <div class="field"><label>To</label><input class="input" id="fl-dest" placeholder="e.g. Mumbai, Tokyo" required /></div>
        </div>
        <div class="row-2">
          <div class="field"><label>Airline</label><input class="input" id="fl-airline" placeholder="e.g. IndiGo, Air India" /></div>
          <div class="field"><label>Price (€)</label><input class="input" id="fl-price" type="number" min="0" value="120" /></div>
        </div>
        <div class="row-2">
          <div class="field"><label>Date</label><input class="input" id="fl-date" type="date" value="${trip.departure_date}" /></div>
          <div class="field"><label>Time</label><input class="input" id="fl-time" type="time" value="09:00" /></div>
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%;">Save Flight</button>
      </form>
    </div>
  `;
}

function renderBudgetTab(trip) {
  const b = trip.budget;
  return `
    <div class="card" style="max-width:640px;">
      <h3 style="margin:0 0 12px;">Simple Budget Estimate</h3>
      <div class="summary-kpi"><span>Total distance</span><strong>${trip.total_distance_km.toLocaleString()} km</strong></div>
      <div class="summary-kpi"><span>Transport (${trip.transport_mode})</span><strong>€${b.transport_eur.toFixed(0)}</strong></div>
      <div class="summary-kpi"><span>Stay / Hotels</span><strong>€${b.accommodation_eur.toFixed(0)}</strong></div>
      <div class="summary-kpi"><span>Food</span><strong>€${b.food_eur.toFixed(0)}</strong></div>
      <div class="summary-kpi"><span>Tickets / Activities</span><strong>€${b.tickets_eur.toFixed(0)}</strong></div>
      <div class="summary-kpi" style="font-size:1.1rem;padding-top:14px;">
        <strong>Total per person</strong><strong style="color:var(--primary);">€${b.per_person_eur.toFixed(0)}</strong>
      </div>
      <p style="font-size:0.84rem;color:#64748b;margin:12px 0 0;">${b.notes}</p>
    </div>
  `;
}

function renderAdventuresTab(trip) {
  const country = trip.countries?.[0] || "";
  const advs = getCountryAdventures(country);
  const stopOpts = trip.days.map((d) => `<option value="${d.day_number}">Stop #${d.day_number} · ${d.city}</option>`).join("");

  return `
    <div>
      <div class="card" style="margin-bottom:14px;padding:14px 16px;">
        <h3 style="margin:0 0 4px;">Adventure activities to try in ${country || "your trip"}</h3>
        <p style="margin:0;font-size:0.86rem;color:#64748b;">Pick a stop and tap <strong>+ Add</strong> to drop any adventure straight into your plan.</p>
      </div>
      <div class="saved-grid">
        ${advs
          .map(
            (a, i) => `
            <div class="card" style="padding:16px;">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:6px;">
                <h4 style="margin:0;font-size:1rem;">${a.name}</h4>
                <span class="pill ${a.level === "Thrill" ? "pill-red" : a.level === "Easy" ? "pill-green" : "pill-amber"}">${a.level || "Moderate"}</span>
              </div>
              <div style="font-size:0.82rem;color:#475569;margin-bottom:4px;"><strong>Best time:</strong> ${a.time}</div>
              <div style="font-size:0.82rem;color:#64748b;margin-bottom:12px;">${a.tip}</div>
              <div style="display:flex;gap:8px;align-items:center;">
                <select class="select" id="adv-tab-day-${i}" style="padding:7px 10px;font-size:0.82rem;">${stopOpts}</select>
                <button type="button" class="btn btn-primary btn-sm" data-add-tab-adv="${i}" data-adv-country="${country}" style="white-space:nowrap;">+ Add</button>
              </div>
            </div>`
          )
          .join("")}
      </div>
    </div>
  `;
}

function renderTrip() {
  const trip = state.currentTrip;
  if (!trip) return `<div class="container"><div class="card">No trip yet. Click <strong>Plan Trip</strong> to start!</div></div>`;

  let content = "";
  if (state.tripSubtab === "route") content = renderRouteTab(trip);
  else if (state.tripSubtab === "adventures") content = renderAdventuresTab(trip);
  else if (state.tripSubtab === "flights") content = renderFlightsTab(trip);
  else content = renderBudgetTab(trip);

  return `
    <div class="container">
      <div class="trip-header">
        <div>
          <h1>${trip.title}</h1>
          <div class="pill-row">
            <span class="pill pill-green">Start: ${trip.origin}</span>
            <span class="pill">${trip.total_distance_km.toLocaleString()} km</span>
            <span class="pill">${trip.transport_mode.toUpperCase()}</span>
            <span class="pill">~€${trip.budget.per_person_eur.toFixed(0)}/person</span>
          </div>
        </div>
        <div style="display:flex;gap:8px;">
          <button class="btn btn-outline btn-sm" id="btn-export">Save JSON</button>
          <button class="btn btn-primary btn-sm" data-nav="create">New Trip</button>
        </div>
      </div>

      <div class="subtabs">
        <button class="subtab ${state.tripSubtab === "route" ? "active" : ""}" data-subtab="route">Route & Map</button>
        <button class="subtab ${state.tripSubtab === "adventures" ? "active" : ""}" data-subtab="adventures">Adventures</button>
        <button class="subtab ${state.tripSubtab === "flights" ? "active" : ""}" data-subtab="flights">Flights (${(trip.flights || []).length})</button>
        <button class="subtab ${state.tripSubtab === "budget" ? "active" : ""}" data-subtab="budget">Budget</button>
      </div>

      ${content}
    </div>
  `;
}

function renderStopDetailModal() {
  if (!state.detailDayNumber || !state.currentTrip) return "";
  const trip = state.currentTrip;
  const idx = trip.days.findIndex((d) => d.day_number === state.detailDayNumber);
  if (idx === -1) return "";
  const day = trip.days[idx];
  const prevDay = idx > 0 ? trip.days[idx - 1] : null;
  const nextDay = idx < trip.days.length - 1 ? trip.days[idx + 1] : null;
  const mainStop = day.stops.find((s) => s.kind === "attraction");
  const transfer = day.stops.find((s) => s.kind === "transfer_city");
  const todoList = (mainStop?.attraction?.description || day.summary || "")
    .split("•")
    .map((x) => x.trim())
    .filter(Boolean);
  const stayLabel = mainStop?.attraction?.category || "1 day";
  const stayCount = Math.max(1, parseInt(stayLabel, 10) || 1);
  const rec = getRecommendedStay(day.city, stayLabel);
  const schedule = buildDailySchedule(day.city, todoList, stayCount);
  const adventures = getCountryAdventures(day.country || trip.countries?.[0] || "");
  const weatherTxt = state.detailWeather
    ? `${state.detailWeather.temperature_c}°C · ${state.detailWeather.summary} (${state.detailWeather.rain_probability}% rain)`
    : "Loading weather...";

  const nextTransfer = nextDay?.stops?.find((s) => s.kind === "transfer_city");
  const nextTravelLabel = nextTransfer
    ? `${nextTransfer.duration_minutes >= 60 ? `${Math.floor(nextTransfer.duration_minutes / 60)}h ${String(nextTransfer.duration_minutes % 60).padStart(2, "0")}m` : `${nextTransfer.duration_minutes}m`}${nextDay.total_distance_km > 0 ? ` (${nextDay.total_distance_km.toFixed(0)} km)` : ""}`
    : "";
  const leaveTime = nextDay
    ? `${nextDay.total_distance_km > 400 ? "Leave by 06:30 AM" : "Leave by 08:30 AM"}${nextTravelLabel ? ` · ${nextTravelLabel}` : ""}`
    : "Final stop — depart anytime";

  const compareRows = state.detailCompare?.modes?.length
    ? `<div class="table-wrap" style="margin-top:8px;">
        <table>
          <thead><tr><th>Option</th><th>Distance</th><th>Time</th><th>Cost/person</th><th>Note</th></tr></thead>
          <tbody>
            ${state.detailCompare.modes
              .map(
                (m) => `<tr>
                  <td><strong>${m.label}</strong></td>
                  <td>${m.distance_km} km</td>
                  <td>${m.duration_label}</td>
                  <td>€${m.cost_per_person_eur.toFixed(0)}</td>
                  <td>${m.practical ? `<span class="pill pill-green">${m.note}</span>` : `<span class="pill pill-red">Not ideal</span>`}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>`
    : prevDay
    ? `<p style="font-size:0.84rem;color:#64748b;">Loading all travel options from ${prevDay.city} to ${day.city}...</p>`
    : `<p style="font-size:0.84rem;color:#64748b;">This is your starting point (#1). Arrive the evening before or morning of ${day.date.split(" ")[0]}.</p>`;

  return `
    <div class="modal-backdrop" id="stop-modal-backdrop">
      <div class="modal-box" role="dialog" aria-modal="true" aria-label="Stop details">
        <button type="button" class="modal-close" id="btn-close-modal" aria-label="Close">✕</button>
        <div style="font-size:0.76rem;font-weight:700;color:var(--primary);text-transform:uppercase;">
          Stop #${day.day_number} of ${trip.days.length}${prevDay ? ` · After ${prevDay.city}` : " · Starting Point"}
        </div>
        <h2 style="margin:4px 0 4px;font-size:1.6rem;">${day.city}</h2>
        <div style="font-size:0.88rem;color:#64748b;">${mainStop?.title || day.summary} · ${day.date}</div>

        <div class="detail-grid">
          <div class="detail-tile">
            <small>Your stay</small>
            <strong>${stayLabel}</strong>
          </div>
          <div class="detail-tile">
            <small>Recommended stay</small>
            <strong>${rec.days}</strong>
          </div>
          <div class="detail-tile">
            <small>Time to spend</small>
            <strong>${rec.perDay}</strong>
          </div>
          <div class="detail-tile">
            <small>Per attraction</small>
            <strong>${rec.perPlace}</strong>
          </div>
          <div class="detail-tile">
            <small>When to leave</small>
            <strong>${leaveTime}</strong>
          </div>
          <div class="detail-tile">
            <small>Weather</small>
            <strong>${weatherTxt}</strong>
          </div>
        </div>

        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px;">
          <div class="stepper">
            <button type="button" data-adj-day="${day.day_number}" data-adj-delta="-1">−</button>
            <span>Adjust stay (${stayLabel})</span>
            <button type="button" data-adj-day="${day.day_number}" data-adj-delta="1">+</button>
          </div>
          <button type="button" class="btn btn-soft btn-sm" id="btn-modal-zoom" data-zoom="${day.day_number}">Zoom on map</button>
          ${nextDay ? `<button type="button" class="btn btn-outline btn-sm" id="btn-modal-next" data-next="${nextDay.day_number}">Next: ${nextDay.city}${nextTravelLabel ? ` · ${nextTravelLabel}` : ""} →</button>` : ""}
        </div>

        ${
          transfer
            ? `<div class="stop-ai" style="background:#eff6ff;border:1px solid #dbeafe;color:#1e3a8a;margin-bottom:14px;">
                <strong>How to reach ${day.city}:</strong> ${transfer.title}<br/>
                <strong>If bus or train is unavailable:</strong> ${transfer.ai_reason}
              </div>`
            : ""
        }

        <div style="margin-bottom:14px;">
          <h4 style="margin:0 0 6px;">What to do in ${day.city}</h4>
          <ul style="margin:0;padding-left:20px;font-size:0.9rem;color:#334155;line-height:1.55;">
            ${todoList.map((t) => `<li>${t}</li>`).join("")}
          </ul>
        </div>

        <div class="stop-ai" style="margin-bottom:14px;">
          <strong>Best daily timing:</strong> Start sightseeing around <strong>08:30–09:00 AM</strong> to beat midday crowds. Lunch <strong>12:30 PM</strong>. Golden hour viewpoint <strong>05:30 PM</strong>.<br/>
          <strong>Why ${stayLabel}:</strong> ${mainStop?.ai_reason || "Flexible pace matching your trip duration."}
        </div>

        <div style="margin-bottom:14px;">
          <h4 style="margin:0 0 8px;">Each day plan — where to go & best time (${stayCount} day${stayCount === 1 ? "" : "s"})</h4>
          <div style="display:grid;gap:8px;">
            ${schedule.days
              .map(
                (sd) => `<div style="background:var(--surface-alt);border-radius:11px;padding:10px 12px;font-size:0.83rem;line-height:1.5;">
                  <strong style="color:var(--primary);display:block;margin-bottom:2px;">${sd.label} in ${day.city}</strong>
                  <div>☀️ <strong>Morning:</strong> ${sd.morning}</div>
                  <div>🍽 <strong>Midday:</strong> ${sd.midday}</div>
                  <div>🧭 <strong>Afternoon:</strong> ${sd.afternoon}</div>
                  <div>🌇 <strong>Evening:</strong> ${sd.evening}</div>
                </div>`
              )
              .join("")}
            ${
              schedule.extra > 0
                ? `<div style="font-size:0.8rem;color:#64748b;padding:4px 2px;">+ ${schedule.extra} flexible slow-travel day(s) for rest, side trips, or favorite spots in ${day.city}.</div>`
                : ""
            }
          </div>
        </div>

        <div style="margin-bottom:14px;">
          <h4 style="margin:0 0 8px;">Adventure & local experiences to try in ${day.country || "this region"}</h4>
          <div style="display:grid;gap:8px;">
            ${adventures
              .map(
                (adv, aIdx) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;border:1px solid var(--border);border-radius:11px;padding:10px 12px;">
                  <div style="font-size:0.83rem;">
                    <strong>${adv.name}</strong>
                    <div style="color:#64748b;font-size:0.77rem;">Best time: ${adv.time} · ${adv.tip}</div>
                  </div>
                  <button type="button" class="btn btn-soft btn-sm" data-add-adv="${aIdx}" data-adv-day="${day.day_number}" data-adv-country="${day.country || trip.countries?.[0] || ""}" style="white-space:nowrap;">+ Add</button>
                </div>`
              )
              .join("")}
          </div>
        </div>

        <div>
          <h4 style="margin:0 0 4px;">All travel options${prevDay ? ` (${prevDay.city} → ${day.city})` : ""}</h4>
          ${compareRows}
        </div>
      </div>
    </div>
  `;
}

function renderAdventurePlanner() {
  const cur = state.advCurrency;
  const fx = FX_RATES_FROM_EUR[cur] || FX_RATES_FROM_EUR.EUR;
  const budgetEur = state.advBudget / fx.rate;
  const allAdvs = [...ADVENTURE_CATALOG, ...state.advCustomCatalog];
  const sq = state.advSearch.trim().toLowerCase();

  let list = allAdvs.filter((a) => {
    if (state.advFilter === "affordable" && a.trial_eur > budgetEur) return false;
    if (state.advFilter === "preferred" && !state.advPreferredIds.includes(a.id)) return false;
    if (sq && !a.name.toLowerCase().includes(sq) && !a.destinations.toLowerCase().includes(sq) && !a.career.toLowerCase().includes(sq)) return false;
    return true;
  });

  // Dynamically recommend any adventure the user searches for!
  const customRec = sq.length >= 2 && list.length === 0 ? buildCustomAdventure(state.advSearch) : null;
  if (customRec) list = [customRec];

  const canTryCount = allAdvs.filter((a) => a.trial_eur <= budgetEur).length;
  const canLearnCount = allAdvs.filter((a) => a.learn_eur <= budgetEur).length;

  const selected = [...allAdvs, ...(customRec ? [customRec] : [])].find((a) => a.id === state.advSelectedId);
  const detailModal = selected
    ? `<div class="modal-backdrop" id="adv-modal-backdrop">
        <div class="modal-box" role="dialog" aria-modal="true">
          <button type="button" class="modal-close" id="btn-close-adv-modal">✕</button>
          <div style="font-size:0.76rem;font-weight:700;color:var(--primary);text-transform:uppercase;">${selected.level} · Career & Certification Guide</div>
          <h2 style="margin:4px 0 12px;font-size:1.55rem;">${selected.icon} ${selected.name}</h2>

          <div class="detail-grid">
            <div class="detail-tile">
              <small>First-time try</small>
              <strong>${fmtMoney(selected.trial_eur, cur)}</strong>
            </div>
            <div class="detail-tile">
              <small>Beginner course</small>
              <strong>${fmtMoney(selected.learn_eur, cur)}</strong>
            </div>
            <div class="detail-tile">
              <small>Master / Pro path</small>
              <strong>${fmtMoney(selected.master_eur, cur)}</strong>
            </div>
          </div>

          <div class="stop-ai" style="margin-bottom:12px;">
            <strong>Best destinations to learn:</strong><br/>${selected.destinations}
          </div>
          <div class="stop-ai" style="margin-bottom:12px;background:#eff6ff;border:1px solid #dbeafe;color:#1e3a8a;">
            <strong>Certification bodies:</strong> ${selected.cert}<br/>
            <strong>How to get certified:</strong> ${selected.cert_steps}
          </div>
          <div class="stop-ai" style="background:var(--primary-soft);color:#065f46;border:1px solid #bbf7d0;">
            <strong>Career & income potential:</strong> ${selected.career}
          </div>
        </div>
      </div>`
    : "";

  return `
    <div class="container">
      <div style="text-align:center;margin-bottom:20px;">
        <h1 style="margin:0 0 6px;font-size:1.9rem;">Adventure & Career Planner</h1>
        <p style="margin:0;color:#64748b;">Search <strong>any adventure in the world</strong>, enter your budget in any currency, and save your preferred ones.</p>
      </div>

      <div class="card" style="max-width:860px;margin:0 auto 20px;">
        <div class="field" style="margin-bottom:14px;">
          <label>Search any adventure (e.g. freediving, hot air balloon, horse riding, wingsuit, sailing, ice climbing...)</label>
          <input class="input" id="adv-search-input" value="${state.advSearch}" placeholder="Type any adventure to get recommendations..." />
        </div>
        <div class="row-3">
          <div class="field" style="margin-bottom:0;">
            <label>Your budget</label>
            <input class="input" type="number" id="adv-budget-input" min="10" step="50" value="${state.advBudget}" />
          </div>
          <div class="field" style="margin-bottom:0;">
            <label>Currency</label>
            <select class="select" id="adv-currency-select">
              ${Object.entries(FX_RATES_FROM_EUR)
                .map(([code, info]) => `<option value="${code}" ${code === cur ? "selected" : ""}>${info.name}</option>`)
                .join("")}
            </select>
          </div>
          <div class="field" style="margin-bottom:0;">
            <label>Filter</label>
            <div class="segmented" style="width:100%;">
              <button type="button" class="seg-btn ${state.advFilter === "all" ? "active" : ""}" data-adv-filter="all" style="flex:1;">All</button>
              <button type="button" class="seg-btn ${state.advFilter === "affordable" ? "active" : ""}" data-adv-filter="affordable" style="flex:1;">In budget</button>
              <button type="button" class="seg-btn ${state.advFilter === "preferred" ? "active" : ""}" data-adv-filter="preferred" style="flex:1;">Preferred (${state.advPreferredIds.length})</button>
            </div>
          </div>
        </div>
        <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;font-size:0.86rem;">
          <span class="pill pill-green">Can try: <strong>${canTryCount} / ${allAdvs.length}</strong></span>
          <span class="pill pill-blue">Can take course: <strong>${canLearnCount} / ${allAdvs.length}</strong></span>
          <span class="pill">Budget ≈ €${Math.round(budgetEur).toLocaleString()}</span>
        </div>
      </div>

      ${customRec ? `<div style="max-width:860px;margin:0 auto 12px;font-size:0.86rem;color:#065f46;font-weight:600;">Showing a custom recommendation for "${state.advSearch}" — tap "Prefer" to save it to your list!</div>` : ""}

      <div class="saved-grid">
        ${list
          .map((a) => {
            const canTry = a.trial_eur <= budgetEur;
            const canLearn = a.learn_eur <= budgetEur;
            const isPref = state.advPreferredIds.includes(a.id);
            const badge = canLearn
              ? `<span class="pill pill-green">Learn inside budget</span>`
              : canTry
              ? `<span class="pill pill-amber">Try inside budget</span>`
              : `<span class="pill pill-red">Need ${fmtMoney(a.trial_eur - budgetEur, cur)} more</span>`;
            return `
              <article class="card clickable" data-open-adv="${a.id}" style="cursor:pointer;">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:8px;">
                  <div>
                    <div style="font-size:0.74rem;font-weight:700;color:var(--primary);text-transform:uppercase;">${a.level}</div>
                    <h3 style="margin:2px 0;">${a.icon} ${a.name}</h3>
                  </div>
                  <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end;">
                    ${badge}
                    <button type="button" class="btn ${isPref ? "btn-primary" : "btn-soft"} btn-sm" data-pref-adv="${a.id}" data-pref-custom="${a.isCustom ? "1" : ""}" style="padding:5px 10px;font-size:0.76rem;">${isPref ? "♥ Preferred" : "♡ Prefer"}</button>
                  </div>
                </div>
                <div class="detail-grid" style="margin:10px 0;">
                  <div class="detail-tile"><small>Try</small><strong>${fmtMoney(a.trial_eur, cur)}</strong></div>
                  <div class="detail-tile"><small>Learn</small><strong>${fmtMoney(a.learn_eur, cur)}</strong></div>
                  <div class="detail-tile"><small>Master / Pro</small><strong>${fmtMoney(a.master_eur, cur)}</strong></div>
                </div>
                <p style="font-size:0.82rem;color:#475569;margin:0 0 6px;"><strong>Best spots:</strong> ${a.destinations}</p>
                <p style="font-size:0.8rem;color:#0d7a5f;font-weight:600;margin:0;">Tap for certification steps & career path →</p>
              </article>`;
          })
          .join("")}
      </div>

      ${list.length === 0 ? `<div class="card" style="text-align:center;"><p style="margin:0;color:#64748b;">No preferred adventures saved yet. Tap <strong>♡ Prefer</strong> on any adventure to build your list!</p></div>` : ""}

      <p style="font-size:0.78rem;color:#64748b;text-align:center;margin-top:16px;">
        Costs, FX rates, and income ranges are illustrative prototype estimates to help you plan & compare budgets.
      </p>
    </div>
    ${detailModal}
  `;
}

function renderAuthModal() {
  if (!state.authModalOpen) return "";
  const isSignup = state.authTab === "signup";
  return `
    <div class="modal-backdrop" id="auth-modal-backdrop">
      <div class="modal-box" style="max-width:440px;" role="dialog" aria-modal="true" aria-label="Sign in to TripPilot AI">
        <button type="button" class="modal-close" id="btn-close-auth">✕</button>
        <h2 style="margin:0 0 6px;">${state.authUser ? "Your Account" : isSignup ? "Create Account" : "Sign in"}</h2>
        <p style="margin:0 0 16px;font-size:0.86rem;color:#64748b;">
          ${state.authUser ? `Signed in as <strong>${state.authUser.name}</strong> (${state.authUser.email}).` : "Optional — save your trips & preferred adventures on this device."}
        </p>

        ${
          state.authUser
            ? `<button type="button" class="btn btn-outline" id="btn-auth-logout" style="width:100%;">Sign out</button>`
            : `<div class="segmented" style="width:100%;margin-bottom:14px;">
                <button type="button" class="seg-btn ${!isSignup ? "active" : ""}" data-auth-tab="signin" style="flex:1;">Sign in</button>
                <button type="button" class="seg-btn ${isSignup ? "active" : ""}" data-auth-tab="signup" style="flex:1;">Create account</button>
              </div>
              <form id="form-auth">
                ${isSignup ? `<div class="field"><label>Full name</label><input class="input" id="auth-name" placeholder="Your name" required /></div>` : ""}
                <div class="field"><label>Email</label><input class="input" type="email" id="auth-email" placeholder="you@example.com" required /></div>
                <div class="field"><label>Password</label><input class="input" type="password" id="auth-password" minlength="4" placeholder="Enter password" required /></div>
                <button type="submit" class="btn btn-primary" style="width:100%;">${isSignup ? "Create account" : "Sign in"}</button>
              </form>
              <button type="button" class="btn btn-ghost" id="btn-auth-guest" style="width:100%;margin-top:8px;">Continue as guest</button>`
        }
      </div>
    </div>
  `;
}

function updateAuthButton() {
  const btn = document.getElementById("btn-auth-open");
  if (!btn) return;
  btn.textContent = state.authUser ? state.authUser.name.split(" ")[0] : "Sign in";
}

function render() {
  const root = document.getElementById("main-content");
  if (!root) return;
  if (state.view === "home") root.innerHTML = renderHome() + renderAuthModal();
  else if (state.view === "create") root.innerHTML = renderPlanTrip() + renderAuthModal();
  else if (state.view === "adventure") root.innerHTML = renderAdventurePlanner() + renderAuthModal();
  else root.innerHTML = renderTrip() + renderStopDetailModal() + renderAuthModal();
  updateAuthButton();
  bindEvents();

  if (state.view === "trip" && state.tripSubtab === "route" && state.currentTrip) {
    renderTripMap("trip-map", state.currentTrip.days, state.showAllDaysOnMap ? null : state.selectedDay);
  }
}

function bindEvents() {
  // Auth Modal
  document.getElementById("btn-close-auth")?.addEventListener("click", () => {
    state.authModalOpen = false;
    render();
  });
  document.getElementById("auth-modal-backdrop")?.addEventListener("click", (e) => {
    if (e.target.id === "auth-modal-backdrop") {
      state.authModalOpen = false;
      render();
    }
  });
  document.getElementById("btn-auth-guest")?.addEventListener("click", () => {
    state.authModalOpen = false;
    toast("Continuing as guest");
    render();
  });
  document.querySelectorAll("[data-auth-tab]").forEach((b) =>
    b.addEventListener("click", () => {
      state.authTab = b.dataset.authTab;
      render();
    })
  );
  document.getElementById("btn-auth-logout")?.addEventListener("click", () => {
    state.authUser = null;
    saveAuthUser(null);
    state.authModalOpen = false;
    toast("Signed out");
    render();
  });
  document.getElementById("form-auth")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = (document.getElementById("auth-email")?.value || "").trim().toLowerCase();
    const password = document.getElementById("auth-password")?.value || "";
    const db = loadAuthUsersDb();
    const pwHash = await hashPassword(password);
    if (state.authTab === "signup") {
      const name = (document.getElementById("auth-name")?.value || "").trim() || email.split("@")[0];
      if (db[email]) return toast("Account already exists — try Sign in");
      db[email] = { name, email, pwHash };
      saveAuthUsersDb(db);
      state.authUser = { name, email };
      saveAuthUser(state.authUser);
      state.authModalOpen = false;
      toast(`Welcome, ${name}!`);
      render();
    } else {
      const rec = db[email];
      if (!rec || rec.pwHash !== pwHash) return toast("Invalid email or password");
      state.authUser = { name: rec.name, email: rec.email };
      saveAuthUser(state.authUser);
      state.authModalOpen = false;
      toast(`Welcome back, ${rec.name}!`);
      render();
    }
  });

  // Adventure Planner
  document.getElementById("adv-search-input")?.addEventListener("input", (e) => {
    state.advSearch = e.target.value;
    render();
    const inp = document.getElementById("adv-search-input");
    if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
  });
  document.querySelectorAll("[data-pref-adv]").forEach((btn) =>
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const id = btn.dataset.prefAdv;
      if (btn.dataset.prefCustom === "1" && !state.advCustomCatalog.some((c) => c.id === id)) {
        state.advCustomCatalog.push(buildCustomAdventure(state.advSearch));
      }
      if (state.advPreferredIds.includes(id)) {
        state.advPreferredIds = state.advPreferredIds.filter((x) => x !== id);
        toast("Removed from Preferred");
      } else {
        state.advPreferredIds.push(id);
        toast("Saved to Preferred!");
      }
      savePreferredAdvs(state.advPreferredIds);
      render();
    })
  );
  document.getElementById("adv-budget-input")?.addEventListener("input", (e) => {
    state.advBudget = Math.max(0, Number(e.target.value) || 0);
    render();
    const inp = document.getElementById("adv-budget-input");
    if (inp) { inp.focus(); }
  });
  document.getElementById("adv-currency-select")?.addEventListener("change", (e) => {
    state.advCurrency = e.target.value;
    render();
  });
  document.querySelectorAll("[data-adv-filter]").forEach((b) =>
    b.addEventListener("click", () => {
      state.advFilter = b.dataset.advFilter;
      render();
    })
  );
  document.querySelectorAll("[data-open-adv]").forEach((card) =>
    card.addEventListener("click", (e) => {
      if (e.target.closest("button")) return;
      state.advSelectedId = card.dataset.openAdv;
      render();
    })
  );
  document.getElementById("btn-close-adv-modal")?.addEventListener("click", () => {
    state.advSelectedId = null;
    render();
  });
  document.getElementById("adv-modal-backdrop")?.addEventListener("click", (e) => {
    if (e.target.id === "adv-modal-backdrop") {
      state.advSelectedId = null;
      render();
    }
  });

  // Home
  document.getElementById("btn-home-plan")?.addEventListener("click", () => navigate("create"));
  document.getElementById("btn-home-sample")?.addEventListener("click", () =>
    runFlexibleTrip({ country: "Japan", start_city: "Tokyo", duration_value: 14, duration_unit: "days", transport_mode: "train", travellers: 1 })
  );
  document.querySelectorAll("[data-quick-country]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const [country, start_city, dv, du, mode] = btn.dataset.quickCountry.split("|");
      runFlexibleTrip({ country, start_city, duration_value: Number(dv), duration_unit: du, transport_mode: mode, travellers: 1 });
    })
  );

  // Plan Trip switch
  document.querySelectorAll("[data-ptype]").forEach((b) =>
    b.addEventListener("click", () => {
      state.planType = b.dataset.ptype;
      render();
    })
  );

  // Country flexible form
  document.getElementById("cf-country")?.addEventListener("input", (e) => {
    state.countryForm.country = e.target.value;
    const rec = getCountryTimeRec(e.target.value);
    const box = document.getElementById("country-rec-box");
    if (box) {
      box.innerHTML = `<div style="font-size:0.86rem;color:#065f46;">
          <strong>Recommended full trip for ${e.target.value || "this country"}: ${rec.label}</strong>
          <div style="font-size:0.8rem;opacity:0.9;margin-top:2px;">${rec.reason}</div>
        </div>
        <button type="button" class="btn btn-primary btn-sm" id="btn-use-rec">Use ${rec.val} ${rec.unit}</button>`;
      document.getElementById("btn-use-rec")?.addEventListener("click", () => {
        state.countryForm.duration_value = rec.val;
        state.countryForm.duration_unit = rec.unit;
        toast(`Set trip time to ${rec.val} ${rec.unit}`);
        render();
      });
    }
  });
  document.getElementById("btn-use-rec")?.addEventListener("click", () => {
    const rec = getCountryTimeRec(state.countryForm.country);
    state.countryForm.duration_value = rec.val;
    state.countryForm.duration_unit = rec.unit;
    toast(`Set trip time to ${rec.val} ${rec.unit}`);
    render();
  });
  document.getElementById("cf-start")?.addEventListener("input", (e) => (state.countryForm.start_city = e.target.value));
  document.getElementById("cf-dur-val")?.addEventListener("input", (e) => (state.countryForm.duration_value = Math.max(1, Number(e.target.value) || 1)));
  document.getElementById("cf-date")?.addEventListener("change", (e) => (state.countryForm.departure_date = e.target.value));
  document.getElementById("cf-travellers")?.addEventListener("input", (e) => (state.countryForm.travellers = Math.max(1, Number(e.target.value) || 1)));
  document.querySelectorAll("[data-cf-unit]").forEach((b) =>
    b.addEventListener("click", () => {
      state.countryForm.duration_unit = b.dataset.cfUnit;
      render();
    })
  );
  document.querySelectorAll("[data-cf-mode]").forEach((b) =>
    b.addEventListener("click", () => {
      state.countryForm.transport_mode = b.dataset.cfMode;
      render();
    })
  );
  document.getElementById("form-country")?.addEventListener("submit", (e) => {
    e.preventDefault();
    runFlexibleTrip(state.countryForm);
  });

  // Worldwide form
  document.getElementById("wf-origin")?.addEventListener("input", (e) => (state.worldForm.origin = e.target.value));
  document.getElementById("wf-date")?.addEventListener("change", (e) => (state.worldForm.departure_date = e.target.value));
  document.getElementById("wf-budget")?.addEventListener("input", (e) => (state.worldForm.budget_per_person = Number(e.target.value) || 500));
  document.getElementById("wf-travellers")?.addEventListener("input", (e) => (state.worldForm.travellers = Number(e.target.value) || 1));
  document.querySelectorAll("[data-wf-mode]").forEach((b) =>
    b.addEventListener("click", () => {
      state.worldForm.transport_mode = b.dataset.wfMode;
      render();
    })
  );
  document.querySelectorAll("[data-wd-inc]").forEach((b) =>
    b.addEventListener("click", () => {
      state.worldForm.destinations[Number(b.dataset.wdInc)].days += 1;
      render();
    })
  );
  document.querySelectorAll("[data-wd-dec]").forEach((b) =>
    b.addEventListener("click", () => {
      const i = Number(b.dataset.wdDec);
      state.worldForm.destinations[i].days = Math.max(1, state.worldForm.destinations[i].days - 1);
      render();
    })
  );
  document.querySelectorAll("[data-wd-rem]").forEach((b) =>
    b.addEventListener("click", () => {
      state.worldForm.destinations.splice(Number(b.dataset.wdRem), 1);
      render();
    })
  );
  document.getElementById("inp-geo")?.addEventListener("input", (e) => (state.geoQuery = e.target.value));
  document.getElementById("inp-geo")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      document.getElementById("btn-geo")?.click();
    }
  });
  document.getElementById("btn-geo")?.addEventListener("click", async () => {
    if (state.geoQuery.trim().length < 2) return toast("Type at least 2 letters");
    state.geoResults = await apiGet(`/api/geocode?q=${encodeURIComponent(state.geoQuery.trim())}`);
    if (!state.geoResults.length) toast("No matches — tap '+ Add directly' to add it!");
    render();
  });
  document.getElementById("btn-geo-direct")?.addEventListener("click", () => {
    const val = state.geoQuery.trim();
    if (!val) return toast("Type a city or country name first");
    state.worldForm.destinations.push({ city: val, country: "", lat: null, lon: null, days: 2 });
    state.geoQuery = "";
    state.geoResults = [];
    toast(`Added ${val}`);
    render();
  });
  document.querySelectorAll("[data-quick-add-dest]").forEach((b) =>
    b.addEventListener("click", async () => {
      const name = b.dataset.quickAddDest;
      try {
        const res = await apiGet(`/api/geocode?q=${encodeURIComponent(name)}`);
        const g = res?.[0];
        if (g) {
          state.worldForm.destinations.push({ city: g.name, country: g.country, lat: g.lat, lon: g.lon, days: 3 });
        } else {
          state.worldForm.destinations.push({ city: name, country: "", lat: null, lon: null, days: 3 });
        }
      } catch {
        state.worldForm.destinations.push({ city: name, country: "", lat: null, lon: null, days: 3 });
      }
      toast(`Added ${name}`);
      render();
    })
  );
  document.querySelectorAll("[data-geo-pick]").forEach((b) =>
    b.addEventListener("click", () => {
      const g = state.geoResults[Number(b.dataset.geoPick)];
      state.worldForm.destinations.push({ city: g.name, country: g.country, lat: g.lat, lon: g.lon, days: 2 });
      state.geoQuery = "";
      state.geoResults = [];
      toast(`Added ${g.name}`);
      render();
    })
  );
  document.getElementById("form-world")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    toast("Building your route...");
    const trip = await apiPost("/api/trips/generate", {
      planning_mode: "fixed",
      origin: state.worldForm.origin,
      departure_date: state.worldForm.departure_date,
      destinations: state.worldForm.destinations,
      transport_mode: state.worldForm.transport_mode,
      budget_per_person: state.worldForm.budget_per_person,
      travellers: state.worldForm.travellers,
      pace: "balanced",
      interests: ["sightseeing", "history", "food"],
    });
    state.currentTrip = trip;
    state.selectedDay = 1;
    state.tripSubtab = "route";
    state.showAllDaysOnMap = true;
    navigate("trip");
  });

  // Trip View
  document.querySelectorAll("[data-subtab]").forEach((b) =>
    b.addEventListener("click", () => {
      state.tripSubtab = b.dataset.subtab;
      render();
    })
  );
  document.querySelectorAll("[data-focus-day]").forEach((b) =>
    b.addEventListener("click", () => {
      state.selectedDay = Number(b.dataset.focusDay);
      state.showAllDaysOnMap = false;
      render();
    })
  );
  document.getElementById("btn-map-mode")?.addEventListener("click", () => {
    state.showAllDaysOnMap = !state.showAllDaysOnMap;
    render();
  });
  document.querySelectorAll("[data-adj-day]").forEach((b) =>
    b.addEventListener("click", async (e) => {
      e.stopPropagation();
      try {
        state.currentTrip = await apiPost(`/api/trips/${state.currentTrip.id}/days/${b.dataset.adjDay}/adjust`, {
          delta: Number(b.dataset.adjDelta),
        });
        toast("Updated days for this stop");
        render();
      } catch {
        toast("Could not adjust days");
      }
    })
  );

  async function openStopDetail(dayNum) {
    if (!state.currentTrip) return;
    state.detailDayNumber = dayNum;
    state.detailWeather = null;
    state.detailCompare = null;
    render();
    const idx = state.currentTrip.days.findIndex((d) => d.day_number === dayNum);
    const day = state.currentTrip.days[idx];
    const prevDay = idx > 0 ? state.currentTrip.days[idx - 1] : null;
    if (!day) return;
    try {
      state.detailWeather = await apiGet(`/api/weather?city=${encodeURIComponent(day.city)}`);
    } catch {}
    if (prevDay) {
      try {
        state.detailCompare = await apiPost("/api/routes/compare", {
          origin_city: prevDay.city,
          destination_city: day.city,
          distance_km: day.total_distance_km > 0 ? day.total_distance_km : undefined,
          travellers: state.currentTrip.travellers || 1,
        });
      } catch {}
    }
    if (state.detailDayNumber === dayNum) render();
  }

  document.querySelectorAll("[data-open-detail]").forEach((card) =>
    card.addEventListener("click", (e) => {
      if (e.target.closest("button") || e.target.closest("input") || e.target.closest("label")) return;
      openStopDetail(Number(card.dataset.openDetail));
    })
  );
  document.getElementById("btn-close-modal")?.addEventListener("click", () => {
    state.detailDayNumber = null;
    render();
  });
  document.getElementById("stop-modal-backdrop")?.addEventListener("click", (e) => {
    if (e.target.id === "stop-modal-backdrop") {
      state.detailDayNumber = null;
      render();
    }
  });
  document.getElementById("btn-modal-zoom")?.addEventListener("click", (e) => {
    state.selectedDay = Number(e.target.dataset.zoom);
    state.showAllDaysOnMap = false;
    state.detailDayNumber = null;
    render();
  });
  document.getElementById("btn-modal-next")?.addEventListener("click", (e) => {
    openStopDetail(Number(e.target.dataset.next));
  });
  document.querySelectorAll("[data-add-tab-adv]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const i = Number(btn.dataset.addTabAdv);
      const advs = getCountryAdventures(btn.dataset.advCountry);
      const adv = advs[i];
      const dayNum = Number(document.getElementById(`adv-tab-day-${i}`)?.value || 1);
      if (!adv || !state.currentTrip) return;
      try {
        state.currentTrip = await apiPost(`/api/trips/${state.currentTrip.id}/stops`, {
          day_number: dayNum,
          title: `Adventure: ${adv.name}`,
          kind: "attraction",
          start_time: "09:00",
          duration_minutes: 180,
          estimated_cost_eur: 30,
          notes: `${adv.level || "Moderate"} · ${adv.time} · ${adv.tip}`,
        });
        toast(`Added "${adv.name}" to Stop #${dayNum}!`);
      } catch {
        toast("Could not add adventure");
      }
    })
  );
  document.querySelectorAll("[data-add-adv]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const advs = getCountryAdventures(btn.dataset.advCountry);
      const adv = advs[Number(btn.dataset.addAdv)];
      if (!adv || !state.currentTrip) return;
      try {
        state.currentTrip = await apiPost(`/api/trips/${state.currentTrip.id}/stops`, {
          day_number: Number(btn.dataset.advDay),
          title: `Adventure: ${adv.name}`,
          kind: "attraction",
          start_time: "09:00",
          duration_minutes: 180,
          estimated_cost_eur: 25,
          notes: `${adv.time} · ${adv.tip}`,
        });
        toast(`Added "${adv.name}" to your trip!`);
        render();
      } catch {
        toast("Could not add experience");
      }
    })
  );
  document.querySelectorAll("[data-done-stop]").forEach((chk) =>
    chk.addEventListener("change", () => {
      const day = state.currentTrip.days.find((d) => d.day_number === Number(chk.dataset.doneDay));
      const stop = day?.stops.find((s) => s.stop_id === chk.dataset.doneStop);
      if (stop) stop.completed = chk.checked;
      render();
    })
  );
  document.getElementById("btn-toggle-add")?.addEventListener("click", () => {
    state.showAddStopForm = !state.showAddStopForm;
    render();
  });
  document.getElementById("form-add-stop")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    state.currentTrip = await apiPost(`/api/trips/${state.currentTrip.id}/stops`, {
      day_number: Number(document.getElementById("cs-day").value),
      title: document.getElementById("cs-title").value.trim(),
      kind: "attraction",
      start_time: document.getElementById("cs-time").value || "14:00",
      estimated_cost_eur: Number(document.getElementById("cs-cost").value) || 0,
    });
    state.showAddStopForm = false;
    toast("Stop added!");
    render();
  });
  document.querySelectorAll("[data-del-stop]").forEach((b) =>
    b.addEventListener("click", async () => {
      state.currentTrip = await apiDelete(`/api/trips/${state.currentTrip.id}/stops/${b.dataset.delStop}`);
      render();
    })
  );
  document.getElementById("form-add-flight")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    state.currentTrip = await apiPost(`/api/trips/${state.currentTrip.id}/flights`, {
      origin: document.getElementById("fl-origin").value.trim(),
      destination: document.getElementById("fl-dest").value.trim(),
      airline: document.getElementById("fl-airline").value.trim(),
      departure_date: document.getElementById("fl-date").value,
      departure_time: document.getElementById("fl-time").value,
      price_eur: Number(document.getElementById("fl-price").value) || 0,
    });
    toast("Flight saved!");
    render();
  });
  document.querySelectorAll("[data-del-flight]").forEach((b) =>
    b.addEventListener("click", async () => {
      state.currentTrip = await apiDelete(`/api/trips/${state.currentTrip.id}/flights/${b.dataset.delFlight}`);
      render();
    })
  );
  document.getElementById("btn-export")?.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(state.currentTrip, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `trippilot-${state.currentTrip.id}.json`;
    a.click();
    toast("Saved JSON file");
  });
}

let deferredInstallPrompt = null;

window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  deferredInstallPrompt = e;
});

function init() {
  document.querySelectorAll("[data-nav]").forEach((b) => b.addEventListener("click", () => navigate(b.dataset.nav)));
  document.getElementById("btn-auth-open")?.addEventListener("click", () => {
    state.authModalOpen = true;
    render();
  });

  // Install mobile app button
  document.getElementById("btn-install-app")?.addEventListener("click", async () => {
    if (deferredInstallPrompt) {
      deferredInstallPrompt.prompt();
      const choice = await deferredInstallPrompt.userChoice;
      if (choice.outcome === "accepted") toast("TripPilot AI installed!");
      deferredInstallPrompt = null;
    } else {
      toast("To install: use your browser menu → Add to Home Screen");
    }
  });

  // Register Service Worker for offline mobile app support
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  render();
}

init();
