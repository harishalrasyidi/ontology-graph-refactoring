# GitHub Draft — Tahap 1: Baseline Neosemantics

## 1. Tujuan dan ruang lingkup

Tahap ini membangun kondisi awal (baseline) hasil pemetaan ontology OBC-ONTO dari RDF/Turtle ke Labeled Property Graph (LPG) menggunakan Neosemantics (n10s) pada Neo4j. Baseline menjadi acuan untuk memahami representasi graph sebelum refactoring Property-to-Label (P2L) dan Property-to-Node (P2N).

Ruang lingkup mencakup verifikasi environment, pencatatan konfigurasi n10s, import file ontology OBC-ONTO.ttl, pemeriksaan statistik graph, distribusi label/relationship, properti node, sampel node dan relationship, RDF List, serta representasi rdf:type. File OBC-ONTO-Instance.ttl tidak termasuk dalam import baseline. Pada tahap ini belum ada transformasi P2L/P2N.

## 2. Environment

| Komponen | Versi / hasil |
| --- | --- |
| Neo4j Desktop | 2.2.1 |
| Neo4j Database Engine | 2026.08.1 |
| Neo4j Edition | Enterprise |
| Cypher | 5 / 25 |
| Neosemantics (n10s) | 2025.06.1 |

Versi engine diperiksa melalui CALL dbms.components(); versi n10s melalui RETURN n10s.version(). Prosedur dan fungsi n10s diperiksa melalui SHOW PROCEDURES dan SHOW FUNCTIONS. Prosedur utama yang tersedia meliputi graphconfig.init, graphconfig.show, rdf.import.fetch, rdf.import.inline, rdf.preview.fetch, dan rdf.preview.inline.

## 3. Konfigurasi n10s

Konfigurasi aktif dibaca melalui CALL n10s.graphconfig.show() dan tidak diubah sebelum import baseline.

| Parameter | Nilai |
| --- | --- |
| handleVocabUris | SHORTEN |
| handleMultival | OVERWRITE |
| handleRDFTypes | LABELS_AND_NODES |
| keepLangTag | FALSE |
| keepCustomDataTypes | FALSE |
| applyNeo4jNaming | FALSE |
| baseSchemaNamespace | neo4j://graph.schema# |
| baseSchemaPrefix | n4sch |
| classLabel | Class |
| subClassOfRel | SCO |
| dataTypePropertyLabel | Property |
| objectPropertyLabel | Relationship |
| subPropertyOfRel | SPO |
| domainRel | DOMAIN |
| rangeRel | RANGE |
| classNamePropName | name |
| relNamePropName | name |

**Catatan konfigurasi:** handleRDFTypes = LABELS_AND_NODES membuat informasi tipe terlihat sebagai label pada individu sekaligus relationship rdf__type. handleMultival = OVERWRITE berpotensi tidak mempertahankan seluruh literal berulang pada predicate yang sama. Dampaknya belum dapat diuji secara memadai dengan contoh pada dataset ini. keepLangTag = FALSE dan keepCustomDataTypes = FALSE juga belum dapat diuji dampaknya karena audit awal sumber tidak menemukan language-tagged literal maupun custom datatype.

Untuk mereproduksi baseline yang sama, baca konfigurasi aktif dan jangan menginisialisasi ulang graph config dengan parameter berbeda tanpa mencatatnya sebagai eksperimen konfigurasi baru.

## 4. Sumber dan prosedur import

Sumber baseline adalah OBC-ONTO.ttl dalam format Turtle. File instance terpisah tidak diimpor. URI berikut menggunakan path lokal komputer eksperimen dan perlu disesuaikan jika dijalankan di lingkungan lain.

```
CALL n10s.rdf.import.fetch(
  "file:///E:/Polban/Semester%206/Bu%20Ade/penelitian/Penelitian%20OBC%20Onto/OBC-Onto_Aminah/OBC-ONTO/OBC-ONTO.ttl",
  "Turtle"
);
```

Pada percobaan awal, graph lama dibersihkan menggunakan:

```
MATCH (n)
DETACH DELETE n;
```

> **Peringatan:** perintah tersebut menghapus seluruh node dan relationship pada database aktif. Jalankan hanya pada database eksperimen yang memang boleh dikosongkan. Pastikan database yang dipilih benar dan siapkan backup bila diperlukan. Jangan menjalankannya pada database produksi atau database yang berisi data lain.
> 

Setelah pembersihan, jumlah node dan relationship diverifikasi nol sebelum import. Import baseline dilakukan tanpa P2L/P2N.

## 5. Hasil baseline

| Metrik | Hasil |
| --- | --- |
| Total node | 321 |
| Total relationship | 797 |
| Jenis label berbeda | 31 |
| Jenis relationship berbeda | 28 |
| Relationship rdf__type | 475 |
| URI target rdf:type berbeda | 28 |

Total 321 node mencakup dua node internal n10s, yaitu _GraphConfig dan _NsPrefDef. Satu node dapat memiliki lebih dari satu label, sehingga jumlah distribusi label tidak boleh dijumlahkan untuk mendapatkan total node.

### 5.1 Distribusi label node

| Label | Jumlah |
| --- | --- |
| Resource | 319 |
| owl__NamedIndividual | 193 |
| ns0__Course | 63 |
| ns0__CourseLearningOutcome | 40 |
| owl__DatatypeProperty | 32 |
| owl__Class | 25 |
| owl__ObjectProperty | 22 |
| ns0__ProgramLearningOutcome | 14 |
| ns0__SubProgramLearningOutcome | 13 |
| ns0__SubjectMatter | 13 |
| ns0__ProgramEducationalObjective | 7 |
| ns0__CognitiveDomain | 6 |
| ns0__AffectiveDomain | 6 |
| ns0__PsychomotoricDomain | 6 |
| ns0__KnowledgeCategory | 4 |
| ns0__NQFKnowledge | 4 |
| ns0__NQFWorkingSkill | 4 |
| ns0__NQFAuthorityResponsibility | 4 |
| ns0__AccreditationOrganization | 3 |
| ns1__Variable | 2 |
| ns0__Curriculum | 2 |
| owl__InverseFunctionalProperty | 2 |
| ns1__IndividualPropertyAtom | 2 |
| ns1__AtomList | 2 |
| ns0__StudyProgram | 2 |
| _GraphConfig | 1 |
| _NsPrefDef | 1 |
| ns0__ReferenceDocument | 1 |
| ns1__Imp | 1 |
| owl__Ontology | 1 |
| owl__AnnotationProperty | 1 |

### 5.2 Distribusi relationship type

| Relationship type | Jumlah |
| --- | --- |
| rdf__type | 475 |
| ns0__hasPLO | 56 |
| ns0__partOf | 35 |
| ns0__hasDomain | 29 |
| rdfs__range | 27 |
| rdfs__domain | 25 |
| rdf__first | 24 |
| rdf__rest | 24 |
| ns0__belongsToCurr | 21 |
| ns0__hasContent | 14 |
| ns0__hasKnowledgeCategory | 13 |
| rdfs__subClassOf | 9 |
| owl__inverseOf | 7 |
| ns0__mappedTo | 7 |
| ns0__hasPEO | 7 |
| owl__equivalentClass | 3 |
| ns0__referTo | 3 |
| owl__oneOf | 3 |
| ns0__belongsToSP | 2 |
| ns1__argument1 | 2 |
| ns1__propertyPredicate | 2 |
| ns1__argument2 | 2 |
| ns0__hasCurriculum | 2 |
| ns0__ploHasCourse | 1 |
| ns1__head | 1 |
| ns1__body | 1 |
| rdfs__subPropertyOf | 1 |
| owl__unionOf | 1 |

## 6. Pemeriksaan struktur LPG

Distribusi properti diperiksa menggunakan:

```
MATCH (n:Resource)
UNWIND keys(n) AS property
RETURN property, count(*) AS totalNodesUsingProperty
ORDER BY totalNodesUsingProperty DESC;
```

Terdapat 33 nama properti pada node Resource. Properti yang paling sering ditemukan adalah uri (319 node), ns0__courseName (61), ns0__label (57), ns0__description (40), ns0__semester (36), ns0__credit (34), ns0__action (14), dan ns0__description_eng (13). Properti lain yang ditemukan antara lain ns0__condition, ns0__criteria, ns0__nqfElement, ns0__nqfLevel, ns0__totalCredit, ns0__curriculumName, ns0__curriculumStartDate, ns0__accreditationScope, ns0__programVision, ns0__programMission, dan ns0__organizationWebsite.

Frekuensi hanya menunjukkan jumlah node yang menggunakan properti; frekuensi tidak cukup untuk menentukan kelayakan P2L/P2N.

Sampel node diperiksa dengan:

```
MATCH (n:Resource)
RETURN labels(n) AS labels, properties(n) AS properties
LIMIT 10;
```

Sampel relationship diperiksa dengan:

```
MATCH (a:Resource)-[r]->(b:Resource)
RETURN
  labels(a) AS sourceLabels,
  properties(a) AS sourceProperties,
  type(r) AS relationshipType,
  properties(r) AS relationshipProperties,
  labels(b) AS targetLabels,
  properties(b) AS targetProperties
LIMIT 15;
```

Pola yang diamati:

- Deklarasi class, object property, dan datatype property tampak sebagai resource dengan label OWL terkait.
- Individu dapat memiliki label owl__NamedIndividual sekaligus label kelas domain seperti ns0__Course atau ns0__ProgramLearningOutcome.
- Literal seperti nama mata kuliah, semester, dan kredit disimpan sebagai properti node.
- URI resource tersimpan pada properti uri; blank node tampak menggunakan URI berbentuk bnode://...
- Predicate domain seperti ns0__hasPLO dan ns0__hasContent menghubungkan resource sumber dan target.
- Relationship rdf__type menghubungkan individu ke node kelas; pada konfigurasi LABELS_AND_NODES, individu juga memiliki label kelas domain.
- Lima belas relationship yang disampel tidak memiliki properti relationship tambahan. Ini hanya hasil sampel, bukan bukti semua relationship kosong dari properti.

## 7. RDF List dan konstruksi ontology

RDF List terlihat melalui rdf__first dan rdf__rest. Relationship rdf__first menghubungkan list cell dengan elemen; rdf__rest menghubungkan cell ke cell berikutnya atau rdf:nil.

Konstruksi pemilik list yang teridentifikasi meliputi owl__oneOf pada definisi kelas, owl__unionOf pada ekspresi kelas, serta ns1__body dan ns1__head pada rule SWRL ns1__Imp.

Penelusuran list menemukan:

- Tiga enumerasi owl:oneOf: AffectiveDomain, CognitiveDomain, dan PsychomotoricDomain; masing-masing memiliki enam individu (total 18).
- Satu owl:unionOf dengan empat kelas: CourseLearningOutcome, ProgramEducationalObjective, ProgramLearningOutcome, dan SubjectMatter.
- Body dan head SWRL R1 masing-masing memiliki satu IndividualPropertyAtom pada list yang diperiksa.
- Rantai list yang ditelusuri berakhir pada rdf:nil.

Hasil ini membuktikan keterlacakan struktur RDF List pada konstruksi yang diperiksa, bukan pelaksanaan semantik OWL/SWRL oleh Neo4j. Saat refactoring, blank node, anggota list, urutan, dan hubungan list dengan pemiliknya harus dipertahankan bila masih diperlukan.

## 8. Verifikasi representasi rdf:type

Dengan handleRDFTypes = LABELS_AND_NODES, tipe terlihat sebagai relationship rdf__type dan label pada node individu. Agregasi menghasilkan 475 relationship rdf__type dengan 28 URI target tipe berbeda. Kelompok terbesar adalah owl:NamedIndividual (193), Course (63), dan CourseLearningOutcome (40).

Query agregasi:

```
MATCH (instance:Resource)-[r:rdf__type]->(class:Resource)
RETURN
  class.uri AS classURI,
  labels(class) AS classLabels,
  count(r) AS totalInstances,
  collect(instance.uri)[0..5] AS sampleInstances
ORDER BY totalInstances DESC;
```

Validasi label OBC membentuk label yang diharapkan dari URI kelas dengan prefix ns0__, lalu membandingkannya dengan labels(instance). Hasil query tidak menemukan mismatch untuk pasangan rdf:type dalam namespace OBC yang diperiksa. Validasi ini tidak mencakup semua tipe OWL/SWRL dan bukan bukti reasoning.

## 9. Audit sumber Turtle dan batas konfigurasi literal

Pemindaian awal file OBC-ONTO.ttl menemukan:

- Tidak ditemukan language-tagged literal seperti @en atau @id.
- Ditemukan typed literal standar seperti xsd:dateTime dan xsd:boolean.
- Tidak ditemukan custom datatype pada pemindaian awal.
- Tidak ditemukan subject-predicate dengan beberapa nilai literal pada pemindaian tekstual heuristik.
- Query properti LIST pada node Resource tidak menemukan nilai LIST.

Karena itu, dampak keepLangTag = FALSE dan keepCustomDataTypes = FALSE belum dapat diuji pada dataset ini. Dampak handleMultival = OVERWRITE juga belum dapat dibuktikan dengan data ini. Tidak ditemukannya properti LIST tidak membuktikan bahwa nilai literal hilang ataupun tidak hilang. Audit sumber merupakan pemindaian awal, bukan parsing RDF menyeluruh atas seluruh literal.

## 10. Prosedur baseline yang dapat diulang

1. Catat versi Neo4j dan n10s:

```
CALL dbms.components()
YIELD name, versions, edition
RETURN name, versions, edition;

RETURN n10s.version() AS n10sVersion;
```

1. Periksa prosedur/fungsi dan konfigurasi n10s:

```
SHOW PROCEDURES
YIELD name
WHERE name STARTS WITH 'n10s.'
RETURN name ORDER BY name;

SHOW FUNCTIONS
YIELD name
WHERE name STARTS WITH 'n10s.'
RETURN name ORDER BY name;

CALL n10s.graphconfig.show();
```

1. Pastikan database eksperimen memang boleh dikosongkan. Perintah berikut destruktif dan hanya boleh dijalankan pada database eksperimen yang telah diverifikasi:

```
MATCH (n)
DETACH DELETE n;
```

1. Import file Turtle menggunakan n10s.rdf.import.fetch seperti pada bagian 4. Sesuaikan URI file dengan lokasi aktual.
2. Catat total node/relationship dan distribusinya menggunakan query pada bagian 5.
3. Periksa properti node, sampel node/relationship, RDF List, dan rdf:type menggunakan query pada bagian 6–8.

### Kriteria baseline untuk file dan konfigurasi yang diuji

| Metrik | Hasil |
| --- | --- |
| Total node termasuk metadata internal n10s | 321 |
| Total relationship | 797 |
| Jenis label berbeda | 31 |
| Jenis relationship berbeda | 28 |
| Relationship rdf__type | 475 |
| Target URI rdf:type berbeda | 28 |
| Properti LIST pada node Resource | Tidak ditemukan |
| Mismatch label untuk tipe OBC | Tidak ditemukan |

Perbedaan hasil saat reproduksi perlu ditelusuri dengan memeriksa versi, konfigurasi, file sumber, database, dan apakah file instance ikut diimpor.

## 11. Kesimpulan dan batasan

Tahap 1 menghasilkan baseline empiris LPG OBC-ONTO melalui n10s. Hasil utama adalah 321 node, 797 relationship, 31 jenis label, 28 jenis relationship, 475 relationship rdf__type, dan 28 URI target tipe yang berbeda. Pemeriksaan struktur node, properti, relationship, RDF List, dan label tipe memberikan dasar untuk analisis mapping pada Tahap 2.

Baseline ini terbatas pada file ontology, versi Neo4j/n10s, dan konfigurasi yang didokumentasikan. Belum ada validasi formal seluruh semantik RDF/OWL, seluruh literal, language tag, custom datatype, atau skenario multivalue. Tahap 1 tidak menerapkan P2L/P2N dan tidak mengklaim adanya optimasi query.

**Status:** selesai sebagai baseline empiris untuk dataset dan konfigurasi yang diuji.
