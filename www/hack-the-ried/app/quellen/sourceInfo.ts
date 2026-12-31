export interface SourceItem {
  source_id: string;
  source_url: string | null;
  enabled: boolean | null;
  interval_seconds: number | null;
  received_at: string | null;
  status: string;
  last_success_at: string | null;
  error?: string | null;
  http_status?: number | null;
  fetched_at?: string | null;
  processed_at?: string | null;
  last_fetch_success_at?: string | null;
  last_processed_at?: string | null;
  completion_recorded?: boolean;
  item_count?: number | null;
  item_count_unit?: string | null;
  published_dataset_count?: number | null;
  error_stage?: string | null;
}


export const SOURCE_INFO: Record<
  string,
  {
    title: string;
    domain: string;
    provider: string;
    providerUrl?: string;
  }
> = {
  "vrn-realtime": {
    title: "VRN GTFS-Realtime (Live-Fahrplandaten)",
    domain: "Mobilität & ÖPNV",
    provider: "Verkehrsverbund Rhein-Neckar",
  },
  vrn: {
    title: "VRN Soll-Fahrplan & Netz (GTFS)",
    domain: "Mobilität & ÖPNV",
    provider: "Verkehrsverbund Rhein-Neckar",
  },
  "delfi-regional-gtfsde": {
    title: "Fahrplan Regionalzüge und S-Bahnen",
    domain: "Mobilität & ÖPNV",
    provider: "DELFI e.V. · GTFS.de (CC BY 4.0)",
    providerUrl: "https://gtfs.de/de/feeds/de_rv/",
  },
  "delfi-fernverkehr-gtfsde": {
    title: "Fahrplan ICE, IC und weitere Fernzüge",
    domain: "Mobilität & ÖPNV",
    provider: "DELFI e.V. · GTFS.de (CC BY 4.0)",
    providerUrl: "https://gtfs.de/de/feeds/de_fv/",
  },
  "gtfsde-realtime": {
    title: "Gemeldete Zugverspätungen und Ausfälle",
    domain: "Mobilität & ÖPNV",
    provider: "GTFS.de (CC BY-SA 4.0)",
    providerUrl: "https://www.gtfs.de/de/realtime/",
  },
  "zakb-calendar": {
    title: "ZAKB Abfallkalender & Leerungstermine",
    domain: "Abfall & Kreislauf",
    provider: "Zweckverband Abfallwirtschaft Kreis Bergstraße",
  },
  "bkg-topplus": {
    title: "BKG TopPlus-Open Raster-Karten",
    domain: "Karten & Geodaten",
    provider: "Bundesamt für Kartographie und Geodäsie",
  },
  "bnetza-chargers": {
    title: "BNetzA Öffentliches Ladesäulenregister",
    domain: "Infrastruktur & E-Mobilität",
    provider: "Bundesnetzagentur",
  },
  "cross7-buerstadt": {
    title: "Cross-7 Veranstaltungskalender",
    domain: "Kultur & Termine",
    provider: "Stadt Bürstadt / Cross-7",
  },
  "hvbg-boris-2024": {
    title: "Amtliche Bodenrichtwertzonen · Stichtag 01.01.2024",
    domain: "Bauen & Wohnen",
    provider: "HVBG · BORIS Hessen",
  },
  "kreis-bergstrasse-bauleitplanung": {
    title: "Bauleitplanungskataster · Bebauungspläne & Satzungen",
    domain: "Bauen & Wohnen",
    provider: "Kreis Bergstraße · GDI-Südhessen (dl-de/by-2-0)",
  },
  "bnetza-broadband-grid": {
    title: "Breitbandverfügbarkeit im 100-m-Raster (Karte)",
    domain: "Infrastruktur & Konnektivität",
    provider: "Bundesnetzagentur · Breitbandatlas",
  },
  "bkg-starkregen-tiefe": {
    title: "Hinweiskarte Starkregengefahren · Überflutungstiefe (Karte)",
    domain: "Umwelt & Gewässer",
    provider: "BKG · Geodatenzentrum (dl-de/by-2-0)",
  },
  "bnetza-broadband-households": {
    title: "Breitbandverfügbarkeit für Privathaushalte",
    domain: "Infrastruktur & Konnektivität",
    provider: "Bundesnetzagentur · Breitbandatlas",
  },
  "hessen-municipal-statistics": {
    title: "Hessische Gemeindestatistik",
    domain: "Statistik & Finanzen",
    provider: "Hessisches Statistisches Landesamt (HSL)",
  },
  "bundeswahlleiterin-2025": {
    title: "Bundestagswahl Wahlbezirke & Ergebnisse",
    domain: "Wahlen & Demokratie",
    provider: "Die Bundeswahlleiterin",
  },
  "osm-regional-addresses": {
    title: "OpenStreetMap Straßen & Adressregister",
    domain: "Karten & Geodaten",
    provider: "OpenStreetMap / Geofabrik Hessen",
  },
  "biblis-adopted-budget": {
    title: "Haushaltsplan der Gemeinde Biblis",
    domain: "Statistik & Finanzen",
    provider: "Gemeinde Biblis",
  },
  "environment-pegel": {
    title: "Pegelstand Rhein bei Worms",
    domain: "Umwelt & Gewässer",
    provider: "Wasserstraßen- und Schifffahrtsverwaltung des Bundes / PEGELONLINE",
  },
  "environment-weather": {
    title: "ICON-Wettermodell für das Ried",
    domain: "Umwelt & Gewässer",
    provider: "Deutscher Wetterdienst / Open-Meteo",
  },
  "environment-radolan": {
    title: "DWD RADOLAN Niederschlagsradar",
    domain: "Umwelt & Gewässer",
    provider: "Deutscher Wetterdienst (DWD Open Data)",
  },
  "environment-mosmix": {
    title: "DWD MOSMIX Stationsvorhersage",
    domain: "Umwelt & Gewässer",
    provider: "Deutscher Wetterdienst (DWD Open Data)",
  },
  "hlnug-groundwater": {
    title: "HLNUG Grundwassermessstellen Ried",
    domain: "Umwelt & Gewässer",
    provider: "Hessisches Landesamt für Naturschutz, Umwelt und Geologie (HLNUG)",
  },
  "autobahn-inventory-a67-electric_charging_station": {
    title: "Autobahn A67 · Ladeangebote · Anbieterinventar ohne Live-Belegung",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-inventory-a67-parking_lorry": {
    title: "Autobahn A67 · Rastplätze · PKW-/LKW-Inventar",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-webcam-discovery-a67": {
    title: "Autobahn A67 · Webcam-Suche (Metadaten)",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-inventory-a5-electric_charging_station": {
    title: "Autobahn A5 · Ladeangebote · Anbieterinventar ohne Live-Belegung",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-inventory-a5-parking_lorry": {
    title: "Autobahn A5 · Rastplätze · PKW-/LKW-Inventar",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-webcam-discovery-a5": {
    title: "Autobahn A5 · Webcam-Suche (Metadaten)",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-inventory-a6-electric_charging_station": {
    title: "Autobahn A6 · Ladeangebote · Anbieterinventar ohne Live-Belegung",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-inventory-a6-parking_lorry": {
    title: "Autobahn A6 · Rastplätze · PKW-/LKW-Inventar",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "autobahn-webcam-discovery-a6": {
    title: "Autobahn A6 · Webcam-Suche (Metadaten)",
    domain: "Mobilität & Infrastruktur",
    provider: "Die Autobahn GmbH des Bundes",
  },
  "traffic-corridors": {
    title: "Verkehrsfluss & Stauvolumen Ried",
    domain: "Mobilität & ÖPNV",
    provider: "Die Autobahn & TomTom Flow / Korridor-Modell",
  },
  "environment-xweather": {
    title: "Blitzortung Blitzimpulse im Ried (5 Minuten)",
    domain: "Umwelt & Wetter",
    provider: "Vaisala Xweather Lightning Network",
  },
  "environment-blitzortung": {
    title: "Blitzortung Live-Gewitterüberwachung",
    domain: "Umwelt & Wetter",
    provider: "Blitzortung.org Community Network",
  },
  "ewr-drinking-water": {
    title: "EWR Trinkwasser-Ampel & Trinkwasseranalyse Wasserwerk Bürstadt",
    domain: "Umwelt & Gewässer",
    provider: "EWR Netz GmbH",
  },
  "invekos-agriculture": {
    title: "INVEKOS Landwirtschaftliche Parzellen & Feldblöcke",
    domain: "Landwirtschaft & Boden",
    provider: "Land Hessen (HMLU / GDI-Hessen)",
  },
  "copernicus-sentinel2": {
    title: "Copernicus Sentinel-2 Satellitenbilder",
    domain: "Umwelt & Erdbeobachtung",
    provider: "Europäische Weltraumorganisation (ESA / Copernicus)",
  },
  "rast-monitor": {
    title: "Rast-Monitor (LKW-Rastplätze Autobahn)",
    domain: "Mobilität & Verkehr",
    provider: "Toll Collect / Mobilithek / rast-monitor.de",
  },
  opensensemap: {
    title: "openSenseMap & senseBox (Bürger-Sensornetzwerk)",
    domain: "Umwelt & Luftqualität",
    provider: "re:edu / Universität Münster & Citizen Science Community",
  },
  uba: {
    title: "Umweltbundesamt (UBA) Luftdaten",
    domain: "Umwelt & Luftqualität",
    provider: "Umweltbundesamt (UBA)",
  },
  "hessen-verkehr": {
    title: "Verkehrsservice Hessen (Hessen Mobil)",
    domain: "Mobilität & Verkehr",
    provider: "Landesverkehrszentrale Hessen / Hessen Mobil",
  },
  "bnetza-emf": {
    title: "Funkanlagen & Standortbescheinigungen",
    domain: "Infrastruktur & Funk",
    provider: "Bundesnetzagentur",
  },
  "ttnmapper": {
    title: "LoRaWAN-Gateways im Ried",
    domain: "Sensorik & Funk",
    provider: "Packet Broker / TTN Mapper",
  },
  "db-openstation-netex": {
    title: "Bahnhöfe & Ausstattung (NeTEx)",
    domain: "Mobilität & ÖPNV",
    provider: "Deutsche Bahn / OpenStation",
  },
  "db-openstation-siri-fm": {
    title: "Aktuelle Aufzugs- & Rolltreppenmeldungen",
    domain: "Mobilität & ÖPNV",
    provider: "Deutsche Bahn / OpenStation",
  },
  "db-fasta": {
    title: "Aufzüge & Rolltreppen (FaSta)",
    domain: "Mobilität & ÖPNV",
    provider: "Deutsche Bahn",
  },
  "db-ris-boards": {
    title: "Bahnhofsabfahrten (RIS Boards)",
    domain: "Mobilität & ÖPNV",
    provider: "Deutsche Bahn",
  },
  "db-ris-stations": {
    title: "Bahnhofsinformationen (RIS Stations)",
    domain: "Mobilität & ÖPNV",
    provider: "Deutsche Bahn",
  },
  "cross7-gross-rohrheim": {
    title: "Veranstaltungskalender Groß-Rohrheim",
    domain: "Kultur & Termine",
    provider: "Gemeinde Groß-Rohrheim / Cross-7",
  },
  "lampertheim-events": {
    title: "Veranstaltungskalender Lampertheim",
    domain: "Kultur & Termine",
    provider: "Stadt Lampertheim",
  },
  "buergerstiftung-biblis-events": {
    title: "Veranstaltungen der Bürgerstiftung Biblis",
    domain: "Kultur & Termine",
    provider: "Bürgerstiftung Biblis",
  },
  "dlrg-lampertheim-events": {
    title: "Kurse & Termine der DLRG Lampertheim",
    domain: "Kultur & Termine",
    provider: "DLRG Ortsverband Lampertheim",
  },
  "sg-huettenfeld-events": {
    title: "Veranstaltungen der SG Hüttenfeld",
    domain: "Kultur & Termine",
    provider: "SG 1946 Hüttenfeld",
  },
  "kkm-buerstadt-events": {
    title: "Veranstaltungen der KKM Bürstadt",
    domain: "Kultur & Termine",
    provider: "KKM Bürstadt",
  },
  "hofheimer-volkslauf": {
    title: "Hofheimer Volkslauf",
    domain: "Sport & Termine",
    provider: "TV 1896 Hofheim/Ried",
  },
  "tv-hofheim-events": {
    title: "Veranstaltungen des TV Hofheim",
    domain: "Sport & Termine",
    provider: "TV 1896 Hofheim/Ried",
  },
  "tv-buerstadt-events": {
    title: "Veranstaltungen des TV Bürstadt",
    domain: "Sport & Termine",
    provider: "TV 1891 Bürstadt",
  },
  "neuschloss-events": {
    title: "Veranstaltungskalender Neuschloß",
    domain: "Kultur & Termine",
    provider: "Lampertheim-Neuschloß",
  },
  "adsblol-ried": {
    title: "Empfangene Flugzeugpositionen im Ried",
    domain: "Mobilität & Luftverkehr",
    provider: "adsb.lol",
  },
  "ogn-ried": {
    title: "Empfangene Segelflugpositionen im Ried",
    domain: "Mobilität & Luftverkehr",
    provider: "Open Glider Network",
  },
  "aisstream-rhein": {
    title: "Empfangene Schiffspositionen auf dem Rhein",
    domain: "Mobilität & Schifffahrt",
    provider: "AISstream",
  },
  "rhein-map": {
    title: "Schiffsempfang Frankenthal–Gernsheim",
    domain: "Mobilität & Schifffahrt",
    provider: "Rhein-Karten-Datenfeed",
  },
  "environment-gbif": {
    title: "Artenbeobachtungen im Ried",
    domain: "Umwelt & Artenvielfalt",
    provider: "Global Biodiversity Information Facility (GBIF)",
  },
  "environment-soil-icon": {
    title: "Bodenmodell ICON",
    domain: "Umwelt & Boden",
    provider: "Deutscher Wetterdienst",
  },
  "environment-pollen-cams": {
    title: "Pollenmodell CAMS",
    domain: "Umwelt & Gesundheit",
    provider: "Copernicus Atmosphere Monitoring Service",
  },
  "environment-discharge-glofas": {
    title: "Abflussvorhersage GloFAS",
    domain: "Umwelt & Gewässer",
    provider: "Copernicus Emergency Management Service",
  },
  "maengelmelder-ried": {
    title: "Öffentlicher Mängelmelder · Worms bis Darmstadt",
    domain: "Soziales & Infrastruktur",
    provider: "Mängelmelder.de",
  },
  "schadlingsradar-ried": {
    title: "Schädlingsmeldungen nach PLZ · Worms bis Darmstadt",
    domain: "Umwelt & Gesundheit",
    provider: "Schädlingsradar.de",
  },
  "copernicus-sentinel2:raster": {
    title: "Sentinel-2 Rasterverarbeitung",
    domain: "Umwelt & Erdbeobachtung",
    provider: "ESA / Copernicus",
  },
  "demographics-published-source": { title: "Demografiedaten", domain: "Bevölkerung", provider: "Anbieter noch nicht hinterlegt" },
  "realestate-published-source": { title: "Immobiliendaten", domain: "Bauen & Wohnen", provider: "Anbieter noch nicht hinterlegt" },
  "economy-published-source": { title: "Wirtschaftsdaten", domain: "Wirtschaft", provider: "Anbieter noch nicht hinterlegt" },
  "finance-published-source": { title: "Finanzdaten", domain: "Finanzen", provider: "Anbieter noch nicht hinterlegt" },
  "elections-published-source": { title: "Wahldaten", domain: "Wahlen", provider: "Anbieter noch nicht hinterlegt" },
  "environment-published-source": { title: "Weitere Umweltdaten", domain: "Umwelt", provider: "Anbieter noch nicht hinterlegt" },
  "social-published-source": { title: "Weitere Sozialdaten", domain: "Soziales", provider: "Anbieter noch nicht hinterlegt" },
  "infrastructure-published-source": { title: "Weitere Infrastrukturdaten", domain: "Infrastruktur", provider: "Anbieter noch nicht hinterlegt" },
  "traffic-published-source": { title: "Weitere Verkehrsdaten", domain: "Verkehr", provider: "Anbieter noch nicht hinterlegt" },
  "energy-meter-feed": { title: "Gemessene Energieerzeugung", domain: "Energie", provider: "Anbieter noch nicht hinterlegt" },
  "reference-catalogue": { title: "Grundradar-Quellenkatalog", domain: "Referenzdaten", provider: "Grundradar", providerUrl: "https://grundradar.de/" },
  "reference-tax": { title: "Grundsteuer-B-Hebesätze", domain: "Referenzdaten", provider: "Grundradar", providerUrl: "https://grundradar.de/" },
  "reference-county-values": { title: "Bodenrichtwerte: Kreismediane", domain: "Referenzdaten", provider: "Grundradar", providerUrl: "https://grundradar.de/" },
  "reference-floodrisk": { title: "Hochwasserrisikoflächen", domain: "Referenzdaten", provider: "WasserBLIcK/BfG und Landesbehörden · Esri Deutschland" },
  "reference-protected": { title: "Schutzgebiete", domain: "Referenzdaten", provider: "BfN · Aufbereitung Esri Deutschland" },
  "reference-monitoring": { title: "Umweltmessstellen", domain: "Referenzdaten", provider: "BfG · Aufbereitung Esri Deutschland" },
  "reference-census": { title: "Zensus 2022: Bevölkerung, Miete und Wohnen", domain: "Referenzdaten", provider: "Statistische Ämter des Bundes und der Länder · Esri Deutschland" },
  "reference-landcover": { title: "Landbedeckung 2021", domain: "Referenzdaten", provider: "BKG · Esri Deutschland" },
  "reference-water-protection": { title: "Trinkwasserschutzgebiete", domain: "Referenzdaten", provider: "HLNUG / Land Hessen" },
  "reference-geology": { title: "Geologie GÜK250", domain: "Referenzdaten", provider: "Bundesanstalt für Geowissenschaften und Rohstoffe (BGR)" },
  "reference-soil": { title: "Bodenübersicht BÜK200", domain: "Referenzdaten", provider: "BGR / Staatliche Geologische Dienste" },
  "reference-heavy-rain": { title: "Starkregenstatistik KOSTRA", domain: "Referenzdaten", provider: "Deutscher Wetterdienst (DWD)" },
  "reference-groundwater-depth": { title: "Mittlerer Grundwasserflurabstand", domain: "Referenzdaten", provider: "Umweltbundesamt (UBA) / MoRE-DE" },
  "reference-heat": { title: "Zusätzliche Tropennächte durch Bebauung", domain: "Referenzdaten", provider: "Deutscher Wetterdienst (DWD)" },
  "reference-radon": { title: "Geogenes Radonpotenzial", domain: "Referenzdaten", provider: "Bundesamt für Strahlenschutz (BfS)" },
  "lampertheim-district-christmas-markets": { title: "Weihnachtsmärkte in Lampertheim und Stadtteilen", domain: "Kultur & Termine", provider: "Stadtmarketing Lampertheim" },
  "hcv-buerstadt-campaign": { title: "Kampagnentermine des HCV Bürstadt", domain: "Kultur & Termine", provider: "HCV Bürstadt" },
  "lampertheim-wanderung-festival-notice": { title: "Spargelwanderung", domain: "Sport & Termine", provider: "Städte Lampertheim und Bürstadt" },
  "lampertheim-spargelfest-festival-notice": { title: "Spargelfest Lampertheim", domain: "Kultur & Termine", provider: "Stadt Lampertheim" },
  "lampertheim-howwemer-festival-notice": { title: "Howwemer Kerb (Lampertheim-Hofheim)", domain: "Kultur & Termine", provider: "Stadt Lampertheim" },
  "lampertheim-kerwe-festival-notice": { title: "Lampertheimer Kerwe", domain: "Kultur & Termine", provider: "Stadt Lampertheim" },
  "tvl-triathlon-regular-offers": { title: "Trainingszeiten TVL Triathlon", domain: "Sport & Termine", provider: "TV 1883 Lampertheim – Triathlon" },
  "tv-gross-rohrheim-gymnastik": { title: "Gymnastikgruppen des TV Groß-Rohrheim", domain: "Sport & Termine", provider: "TV Groß-Rohrheim" },
  "rompin-stompin-regular-offers": { title: "Line-Dance-Kurse in Biblis", domain: "Sport & Termine", provider: "Rompin Stompin Line Dancer Biblis e.V." },
  "tv-buerstadt-lauftreff": { title: "Lauftreff des TV Bürstadt", domain: "Sport & Termine", provider: "TV 1891 Bürstadt" },
  "tv-gross-rohrheim-lauftreff": { title: "Lauftreff des TV Groß-Rohrheim", domain: "Sport & Termine", provider: "TV Groß-Rohrheim" },
  "musikkiste-gross-rohrheim-events": { title: "Veranstaltungen der Musikkiste", domain: "Kultur & Termine", provider: "Musikkiste Groß-Rohrheim" },
  "gross-rohrheim-community-notice-events": { title: "Termine aus Gemeindemitteilungen Groß-Rohrheim", domain: "Kultur & Termine", provider: "Gemeinde Groß-Rohrheim" },
  "gross-rohrheim-long-term-events": { title: "Langfristige Termine Groß-Rohrheim (Maimarkt, Kirchweih)", domain: "Kultur & Termine", provider: "Gemeinde Groß-Rohrheim" },
  "gross-rohrheim-news-events": { title: "Termine aus dem Gemeinde-Newsfeed Groß-Rohrheim", domain: "Kultur & Termine", provider: "Gemeinde Groß-Rohrheim" },
  "tc74-saisonabschluss-2026": { title: "Saisonabschluss TC 74 (11.10.2026)", domain: "Sport & Termine", provider: "TC 74 Groß-Rohrheim" },
  "nasa-ecostress": { title: "ECOSTRESS-Wärmebilder (Szenenkatalog)", domain: "Umwelt & Erdbeobachtung", provider: "NASA / JPL · Earthdata" },
  "nasa-firms": { title: "FIRMS-Hitzepunkte (VIIRS)", domain: "Umwelt & Erdbeobachtung", provider: "NASA FIRMS" },
  "inaturalist-ried": { title: "iNaturalist-Beobachtungen im Ried", domain: "Umwelt & Artenvielfalt", provider: "iNaturalist" },
  "ried-griesheim-flugfeld": { title: "Webcam August-Euler-Flugplatz Griesheim", domain: "Webcams (deaktiviert)", provider: "Technische Universität Darmstadt / HRZ" },
  "ried-melibokus-panorama": { title: "Webcam Melibokus-Panorama", domain: "Webcams (deaktiviert)", provider: "melibokus.com" },
  "ried-heppenheim-flugfeld": { title: "Webcam Flugplatz Heppenheim", domain: "Webcams (deaktiviert)", provider: "Aero-Club Heppenheim Kreis Bergstraße e.V." },
  "ried-oppenheim-flugfeld": { title: "Webcam Flugplatz Oppenheim", domain: "Webcams (deaktiviert)", provider: "Aero-Club Oppenheim-Guntersblum am Rhein e.V." },
  "project4-events": { title: "Veranstaltungen von Project4 Events", domain: "Kultur & Termine", provider: "Project4 Events" },
  "astronomy-engine:hessisches-ried-v1": { title: "Sonnen- und Mondstand (berechnet)", domain: "Umwelt & Wetter", provider: "Eigene Berechnung mit Astronomy Engine" },
  "environment-entsoe-generation": { title: "Stromerzeugung Deutschland", domain: "Energie", provider: "ENTSO-E Transparency Platform" },
  "environment-entsoe-load": { title: "Stromverbrauch Deutschland (Last)", domain: "Energie", provider: "ENTSO-E Transparency Platform" },
  "environment-entsoe-price": { title: "Day-Ahead-Strompreis Deutschland–Luxemburg", domain: "Energie", provider: "ENTSO-E Transparency Platform" },
  "nasa-ecostress:raster": { title: "ECOSTRESS-Rasterverarbeitung", domain: "Umwelt & Erdbeobachtung", provider: "NASA / JPL · Earthdata" },
  "heimatverein-nordheim-events": { title: "Termine Heimatverein Nordheim", domain: "Kultur & Termine", provider: "Heimatverein Nordheim" },
  "filminsel-biblis-events": { title: "Programm Filminsel Biblis", domain: "Kultur & Termine", provider: "Filminsel Biblis" },
  "bv-lampertheim-events": { title: "Termine BV Lampertheim", domain: "Sport & Termine", provider: "BV Lampertheim" },
  "sf-buerstadt-events": { title: "Termine Sportfreunde Bürstadt", domain: "Sport & Termine", provider: "Sportfreunde Bürstadt" },
  "pbc-buerstadt-calendar": { title: "Termine Pfeil- und Bogen-Club Bürstadt", domain: "Sport & Termine", provider: "Pfeil- und Bogen-Club Bürstadt 1995 e.V." },
  "ekhn-dekanat-bergstrasse-termine": { title: "Termine Evangelisches Dekanat Bergstraße", domain: "Kultur & Termine", provider: "Evangelisches Dekanat Bergstraße" },
  "riedbogen-gottesdienste": { title: "Gottesdienste im Riedbogen", domain: "Kultur & Termine", provider: "Ev. Kirchengemeinden im Riedbogen" },
  "pfarrei-suedliches-ried-gottesdienste": { title: "Gottesdienste Pfarrei Südliches Ried", domain: "Kultur & Termine", provider: "Kath. Pfarrei Alfred Delp Südliches Ried" },
  "pfarrei-suedliches-ried-termine": { title: "Termine Pfarrei Südliches Ried", domain: "Kultur & Termine", provider: "Kath. Pfarrei Alfred Delp Südliches Ried" },
  "drk-blutspende-termine": { title: "DRK-Blutspendetermine", domain: "Soziales & Infrastruktur", provider: "DRK-Blutspendedienste" },
  "biblis-council-meetings": { title: "Sitzungstermine Gemeinde Biblis", domain: "Wahlen & Demokratie", provider: "Gemeinde Biblis" },
  "lampertheim-council-meetings": { title: "Sitzungstermine Stadt Lampertheim", domain: "Wahlen & Demokratie", provider: "Stadt Lampertheim" },
  "gross-rohrheim-council-meetings": { title: "Sitzungstermine Gemeinde Groß-Rohrheim", domain: "Wahlen & Demokratie", provider: "Gemeinde Groß-Rohrheim" },
  "kreis-bergstrasse-council-meetings": { title: "Sitzungstermine Kreis Bergstraße", domain: "Wahlen & Demokratie", provider: "Kreis Bergstraße", providerUrl: "https://sessionnet.owl-it.de/kreis-bergstrasse/bi/info.asp" },
  "kreis-bergstrasse-council-information": { title: "Kreistag Bergstraße: Beschlüsse, Vorlagen & Kreisrecht", domain: "Wahlen & Demokratie", provider: "Kreis Bergstraße", providerUrl: "https://sessionnet.owl-it.de/kreis-bergstrasse/bi/info.asp" },
};
