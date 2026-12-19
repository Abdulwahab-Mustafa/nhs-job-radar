{
  "poll": {
    "staffGroup": "MEDICAL_AND_DENTAL",
    "sort": "publicationDateDesc",
    "limit": 100
  },
  "use_published_from": true,
  "overlap_hours": 3,
  "baseline_max_pages": 5,
  "poll_interval_minutes": 5,
  "alert_filter": {
    "enabled": true,
    "include_title_words": [
      "junior",
      "fellow",
      "sho",
      "trust doctor",
      "trust grade",
      "locally employed",
      "clinical",
      "foundation",
      "fy1",
      "fy2",
      "ct1",
      "ct2",
      "st1",
      "st2",
      "led",
      "doctor",
      "house officer",
      "resident medical officer",
      "rmo",
      "teaching"
    ],
    "exclude_title_words": [
      "nurse",
      "receptionist",
      "support worker",
      "chef",
      "technician",
      "porter",
      "practitioner - scrub",
      "theatre practitioner",
      "pharmacist",
      "physiologist",
      "cleaner",
      "administrator",
      "gp partner",
      "salaried gp",
      "arrs gp",
      "general practitioner",
      "dentist",
      "dental",
      "consultant",
      "senior",
      "sr",
      "registrar",
      "specialty doctor",
      "speciality doctor",
      "specialist",
      "associate specialist",
      "staff grade",
      "higher",
      "st3+",
      "st3",
      "st4",
      "st5",
      "st6",
      "st7",
      "st8",
      "eqv to st3",
      "programme director",
      "director",
      "lead",
      "associate dean",
      "clinical lead",
      "post cct",
      "post-cct",
      "advanced clinical practitioner",
      "advanced clinical fellow",
      "advanced training fellow",
      "ct3",
      "ct4"
    ],
    "level_sho_words": [
      "junior",
      "sho",
      "standard",
      "st1",
      "st2",
      "ct1",
      "ct2",
      "fy1",
      "fy2",
      "foundation",
      "house officer",
      "trust grade"
    ]
  },
  "telegram": {
    "send_alerts": false,
    "max_alerts_per_run": 15
  },
  "cloud": {
    "window_hours": 12,
    "max_alerts_per_run": 20,
    "baseline_pages": 3,
    "heartbeat_utc_hour": 6,
    "failure_alert_after": 6,
    "keep_days": 14,
    "alerts_enabled": false
  },
  "specialty_mode": "strict",
  "specialties": {
    "target": {
      "Acute Medicine": [
        "acute medicine",
        "acute medical",
        "amu",
        "acute internal*"
      ],
      "Emergency Medicine": [
        "emergency medicine",
        "emergency department",
        "accident and emergency",
        "a&e",
        "emergency care",
        "ed"
      ],
      "General Internal Medicine": [
        "general internal medicine",
        "internal medicine",
        "general medicine",
        "general medical",
        "gim"
      ],
      "Cardiothoracic Surgery": [
        "cardiothoracic",
        "cardiac surgery",
        "thoracic surgery"
      ],
      "Ear, Nose and Throat (ENT)": [
        "ent",
        "ear nose and throat",
        "ear, nose and throat",
        "otolaryng*",
        "head and neck",
        "rhinology",
        "laryngology",
        "otology"
      ],
      "General Surgery": [
        "general surgery",
        "general surgical",
        "colorectal",
        "upper gi",
        "hpb",
        "breast surgery",
        "bariatric",
        "emergency general surgery",
        "egs",
        "upper gastrointestinal",
        "lower gi",
        "hepatobiliary"
      ],
      "Neurosurgery": [
        "neurosurg*",
        "neuro surgery",
        "neuro-surgery"
      ],
      "Oral and Maxillofacial Surgery": [
        "maxillofacial",
        "omfs",
        "oral surgery"
      ],
      "Paediatric Surgery": [
        "paediatric surgery",
        "paediatric surgical",
        "pediatric surgery",
        "paediatric urology",
        "neonatal surgery"
      ],
      "Plastic Surgery": [
        "plastic*",
        "reconstructive",
        "burns",
        "hand surgery",
        "microsurgery"
      ],
      "Trauma and Orthopaedic Surgery": [
        "trauma and orthopaedic*",
        "trauma & orthopaedic*",
        "orthopaedic*",
        "orthopedic*",
        "t&o",
        "trauma and ortho*",
        "shoulder and elbow",
        "hand and wrist",
        "foot and ankle",
        "arthroplasty",
        "knee",
        "hip"
      ],
      "Urology": [
        "urolog*"
      ],
      "Vascular Surgery": [
        "vascular",
        "endovascular"
      ],
      "Education": [
        "education",
        "teaching",
        "teacher"
      ],
      "Research": [
        "research",
        "academic"
      ],
      "Ophthalmology": [
        "ophthalm*",
        "retina",
        "cataract",
        "glaucoma",
        "eye",
        "oculoplastic*"
      ]
    },
    "other": {
      "Psychiatry": [
        "psychiatr*",
        "mental health",
        "camhs"
      ],
      "Paediatrics": [
        "paediatric*",
        "pediatric*",
        "neonatal"
      ],
      "Anaesthetics": [
        "anaesth*",
        "anesth*"
      ],
      "Critical Care": [
        "critical care",
        "intensive care",
        "icu",
        "itu"
      ],
      "Cardiology": [
        "cardiology",
        "cardiac"
      ],
      "Respiratory": [
        "respiratory"
      ],
      "Gastroenterology": [
        "gastro*",
        "endoscopy",
        "hepatology"
      ],
      "Older People's Medicine": [
        "geriatric*",
        "older people",
        "frailty",
        "elderly"
      ],
      "Neurology / Stroke": [
        "neurology",
        "stroke"
      ],
      "Renal / Endocrine / Diabetes": [
        "renal",
        "nephrology",
        "endocrin*",
        "diabetes"
      ],
      "Oncology / Haematology": [
        "oncology",
        "haematology",
        "cancer"
      ],
      "Obstetrics and Gynaecology": [
        "obstetric*",
        "gynae*"
      ],
      "Radiology / Pathology": [
        "radiology",
        "pathology",
        "microbiology",
        "histopathology"
      ],
      "Palliative / Hospice": [
        "palliative",
        "hospice"
      ],
      "Dermatology / Rheumatology": [
        "dermatology",
        "rheumatology"
      ],
      "Public Health / Other": [
        "public health",
        "occupational"
      ]
    }
  }
}
