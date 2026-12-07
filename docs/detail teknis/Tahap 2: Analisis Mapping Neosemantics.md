# Tahap 2: Analisis Mapping Neosemantics

## 1. Tujuan dan ruang lingkup

Tahap 2 menganalisis bagaimana konstruksi RDF/OWL pada ontology OBC-ONTO direpresentasikan oleh Neosemantics (n10s) dalam LPG hasil import Tahap 1. Analisis membedakan struktur RDF yang dapat ditelusuri, informasi yang terverifikasi sebagian, dan semantik formal yang belum tentu dieksekusi Neo4j.

Sumber yang dianalisis adalah OBC-ONTO.ttl, bukan file instance terpisah. Tidak ada perubahan pada graph Neo4j dan tidak ada P2L/P2N pada tahap ini. Temuan berlaku untuk versi Neo4j, n10s, konfigurasi, dan file yang digunakan pada baseline Tahap 1.

## 2. Empat aturan dasar mapping

Empat aturan berikut digunakan sebagai kerangka membaca hasil mapping pada dataset dan konfigurasi penelitian ini:

1. **Resource menjadi node.** Resource RDF yang menjadi subject atau object direpresentasikan sebagai node. Blank node juga menjadi node; identitasnya perlu dipertahankan dan tidak boleh digabung hanya karena memiliki tipe sama.
2. **Object literal menjadi property.** Jika object triple berupa literal (string, integer, boolean, tanggal, dan sebagainya), nilainya disimpan sebagai property pada node subject.
3. **Object berupa resource menjadi relationship.** Jika object merupakan URI/resource lain, predicate direpresentasikan sebagai relationship antara node subject dan object.
4. **rdf:type menjadi label dan relationship.** Pada konfigurasi baseline handleRDFTypes = LABELS_AND_NODES, tipe resource terlihat sebagai label individu sekaligus dipertahankan sebagai relationship rdf__type.

Aturan tersebut menjelaskan bentuk representasi hasil mapping, bukan aturan optimasi P2L/P2N dan bukan bukti bahwa Neo4j menjalankan reasoning RDF/OWL.

## 3. Inventaris konstruksi sumber Turtle

Inventaris berikut berasal dari pemindaian teks sumber, bukan parsing RDF formal.

| Konstruksi | Jumlah |
| --- | --- |
| rdf:type owl:Class | 25 |
| rdf:type owl:ObjectProperty | 22 |
| rdf:type owl:DatatypeProperty | 32 |
| rdf:type owl:AnnotationProperty | 1 |
| rdfs:subClassOf | 9 |
| rdfs:domain | 25 |
| rdfs:range | 27 |
| owl:inverseOf | 7 |
| rdfs:subPropertyOf | 1 |
| owl:equivalentClass | 3 |
| owl:oneOf | 3 |
| owl:unionOf | 1 |
| owl:Restriction | 0 |
| owl:disjointWith | 0 |

Sumber juga memuat satu rule SWRL (swrl:Imp) dengan swrl:body dan swrl:head. Konstruksi yang tidak ditemukan pada sumber tidak dapat digunakan untuk menyimpulkan dukungan atau ketidakdukungan n10s.

## 4. Matriks analisis konstruksi RDF/OWL

| Konstruksi | Representasi yang terlihat | Status pada dataset |
| --- | --- | --- |
| Class | Resource berlabel owl__Class | Teramati |
| ObjectProperty | Resource berlabel owl__ObjectProperty; assertion antar-resource sebagai relationship | Teramati sebagian |
| DatatypeProperty | Resource berlabel owl__DatatypeProperty; literal sebagai properti node | Teramati sebagian |
| Named individual / rdf:type | Label kelas pada individu dan relationship rdf__type | Terverifikasi |
| rdfs:subClassOf | Relationship rdfs__subClassOf | Sembilan pasangan cocok dengan sumber |
| rdfs:domain / rdfs:range | Relationship rdfs__domain / rdfs__range | Terverifikasi pada deklarasi yang diperiksa |
| owl:inverseOf | Relationship owl__inverseOf | Tujuh pasangan ditemukan |
| rdfs:subPropertyOf | Relationship rdfs__subPropertyOf | Satu pasangan ditemukan |
| owl:equivalentClass | Relationship dan blank node ekspresi kelas | Tiga pasangan konseptual ditemukan |
| owl:oneOf / owl:unionOf | Link ke list head, rdf__first, rdf__rest | Struktur dan anggota ditelusuri |
| SWRL | Node rule, body/head, atom, variable, RDF List | Struktur Rule R1 ditelusuri |
| Annotation property | Resource berlabel owl__AnnotationProperty | Satu deklarasi teramati |
| Restriction / disjointness | Tidak ditemukan pada sumber | Tidak ada contoh uji |

## 5. Pemeriksaan deklarasi property dan metadata schema

Deklarasi object/datatype property terlihat sebagai node Resource dengan label OWL terkait. Metadata schema dapat diperiksa melalui relationship rdfs__domain, rdfs__range, owl__inverseOf, dan rdfs__subPropertyOf.

```
MATCH (p:Resource)
WHERE 'owl__ObjectProperty' IN labels(p)
   OR 'owl__DatatypeProperty' IN labels(p)
OPTIONAL MATCH (p)-[r]->(target:Resource)
WHERE type(r) IN [
  'rdfs__domain',
  'rdfs__range',
  'owl__inverseOf',
  'rdfs__subPropertyOf'
]
RETURN
  p.uri AS propertyURI,
  labels(p) AS propertyLabels,
  type(r) AS schemaRelationship,
  target.uri AS targetURI,
  labels(target) AS targetLabels
ORDER BY propertyURI, schemaRelationship;
```

Contoh yang diperiksa:

- courseName memiliki domain Course dan range xsd:string.
- coveredInCourse terhubung dengan coversContent melalui inverse metadata.
- awardedDegree memiliki rdfs:subPropertyOf owl:topDataProperty.

Nilai schema relationship yang kosong pada hasil OPTIONAL MATCH tidak otomatis menunjukkan mapping gagal. Deklarasi sumber perlu diperiksa karena sebagian property memang tidak memiliki domain/range.

### 5.1 Domain union pada property label

Property label memiliki domain berupa blank node yang merupakan ekspresi kelas anonim dengan owl:unionOf.

```
MATCH (p:Resource {
  uri: 'http://www.semanticweb.org/ami/ontologies/2024/0/OBC#label'
})-[:rdfs__domain]->(expression:Resource)-[:owl__unionOf]->(head:Resource)
MATCH path = (head)-[:rdf__rest*0..]->(cell:Resource)
MATCH (cell)-[:rdf__first]->(member:Resource)
RETURN
  length(path) AS position,
  member.uri AS memberURI,
  labels(member) AS memberLabels
ORDER BY position;
```

Empat anggota ditemukan dan urutannya cocok dengan sumber: CourseLearningOutcome, ProgramEducationalObjective, ProgramLearningOutcome, dan SubjectMatter. Struktur union dapat ditelusuri melalui blank node dan RDF List. Hal ini tidak berarti Neo4j menjalankan semantik union OWL.

### 5.2 Validasi domain dan range

```
MATCH (p:Resource)
WHERE 'owl__ObjectProperty' IN labels(p)
   OR 'owl__DatatypeProperty' IN labels(p)
WITH p
OPTIONAL MATCH (p)-[:rdfs__domain]->(d:Resource)
WITH p, collect(DISTINCT d.uri) AS domainURIs
OPTIONAL MATCH (p)-[:rdfs__range]->(r:Resource)
RETURN
  p.uri AS propertyURI,
  labels(p) AS propertyLabels,
  domainURIs,
  collect(DISTINCT r.uri) AS rangeURIs
ORDER BY propertyURI;
```

Pasangan yang diperiksa konsisten dengan sumber. Contoh: courseName (Course, xsd:string), belongsToCurr (ProgramEducationalObjective, Curriculum), coversContent (Course, SubjectMatter), hasCourse (Curriculum, Course), hasDomain (LearningOutcome, LearningDomain), dan spName (StudyProgram, xsd:string).

Beberapa property memang tidak memiliki domain/range pada sumber, antara lain accreditationName, accreditationScope, awardedDegree, hasContent, hasKnowledgeCategory, dan mappedTo. Property action, condition, dan criteria memiliki domain LearningOutcome, tetapi tidak memiliki range. Property label memiliki domain blank node ekspresi union dan range xsd:string.

**Kesimpulan:** ketiadaan metadata pada beberapa property bukan otomatis kehilangan mapping. Metadata schema yang ada dapat ditelusuri; penyimpanannya tidak membuktikan inferensi domain/range.

### 5.3 inverseOf dan subPropertyOf

Tujuh pasangan owl:inverseOf ditemukan:

- belongsToCurr → hasPEO
- belongsToSP → hasCurriculum
- coveredInCourse → coversContent
- hasCLO → includedInCourse
- hasCourse → includedInCurr
- hasPLO → ploHasCourse
- hasPart → partOf

Satu pasangan rdfs:subPropertyOf ditemukan: awardedDegree → owl:topDataProperty.

```
MATCH (p:Resource)
WHERE 'owl__ObjectProperty' IN labels(p)
   OR 'owl__DatatypeProperty' IN labels(p)
OPTIONAL MATCH (p)-[:owl__inverseOf]->(inv:Resource)
WITH p, collect(DISTINCT inv.uri) AS inverseURIs
OPTIONAL MATCH (p)-[:rdfs__subPropertyOf]->(super:Resource)
RETURN
  p.uri AS propertyURI,
  inverseURIs,
  collect(DISTINCT super.uri) AS superPropertyURIs
ORDER BY propertyURI;
```

Metadata inverse/subproperty yang tersimpan tidak membuktikan assertion antar-individu otomatis dibalik atau inferensi subproperty dijalankan.

## 6. equivalentClass dan oneOf

### 6.1 equivalentClass

```
MATCH (c:Resource)-[r:owl__equivalentClass]-(other:Resource)
RETURN
  c.uri AS classURI,
  labels(c) AS classLabels,
  other.uri AS equivalentClassURI,
  labels(other) AS equivalentClassLabels
ORDER BY classURI, equivalentClassURI;
```

Query undirected menghasilkan enam baris karena tiga pasangan yang sama tampil dua kali dengan arah terbalik. Setelah duplikasi arah diperhitungkan, terdapat tiga pasangan konseptual antara blank node ekspresi kelas dan kelas bernama: AffectiveDomain, CognitiveDomain, dan PsychomotoricDomain. Ketiganya konsisten dengan tiga deklarasi sumber. Struktur relationship dan blank node dapat ditelusuri; Neo4j tidak otomatis menyatukan identitas kelas atau menjalankan equivalence reasoning hanya karena relationship tersedia.

### 6.2 oneOf

```
MATCH (c:Resource)-[:owl__oneOf]->(head:Resource)
MATCH path = (head)-[:rdf__rest*0..]->(cell:Resource)
MATCH (cell)-[:rdf__first]->(member:Resource)
RETURN
  c.uri AS enumeratedClassURI,
  labels(c) AS classLabels,
  length(path) AS position,
  member.uri AS memberURI,
  labels(member) AS memberLabels
ORDER BY enumeratedClassURI, position;
```

Tiga enumerasi ditemukan, masing-masing memiliki enam anggota:

| Kelas | Anggota | Jumlah |
| --- | --- | --- |
| CognitiveDomain | C1_Remember, C2_Understand, C3_Apply, C4_Analyse, C5_Evaluate, C6_Create | 6 |
| PsychomotoricDomain | P1_PsychomotorPerceive, P2_Activate, P3_Execute, P4_Manoeuvre, P5_PsychomotorJudge, P6_PsychomotorCreate | 6 |
| AffectiveDomain | A1_Perceive, A2_React, A3_Conform, A4_Validate, A5_AffectiveJudge, A6_AffectiveCreate | 6 |

Total 18 anggota dapat ditelusuri pada posisi 0–5. Ketiga rantai list berakhir pada rdf:nil dengan enam langkah rdf:rest. Anggota memiliki label owl__NamedIndividual dan label domain yang sesuai. Hasil ini menunjukkan preservasi struktur enumerasi pada graph, bukan penegakan batasan kelas oleh Neo4j.

## 7. Annotation property, SWRL, dan literal bertipe

### 7.1 Annotation property

Ditemukan satu annotation property:

- URI: http://swrl.stanford.edu/ontologies/3.3/swrla.owl#isRuleEnabled
- Label: Resource, owl__AnnotationProperty
- Memiliki relationship rdf__type menuju owl:AnnotationProperty.

### 7.2 SWRL Rule R1

Satu rule SWRL ditemukan dengan URI blank node dan label ns1__Imp. Properti yang terlihat: rdfs__label = R1, rdfs__comment = string kosong, dan ns2__isRuleEnabled = true.

Rule memiliki relationship ns1__body dan ns1__head menuju dua node ns1__AtomList. Masing-masing list memiliki satu ns1__IndividualPropertyAtom dan berakhir pada rdf:nil.

| Bagian | Atribut | Nilai |
| --- | --- | --- |
| Body | ns1__propertyPredicate | OBC#partOf |
| Body | ns1__argument1 | SLO |
| Body | ns1__argument2 | PEO |
| Head | ns1__propertyPredicate | OBC#hasPart |
| Head | ns1__argument1 | PEO |
| Head | ns1__argument2 | SLO |

Representasi konseptual rule: partOf(SLO, PEO) → hasPart(PEO, SLO). Struktur rule, body/head, atom, predicate, dan variabel dapat ditelusuri. Ini bukan bukti bahwa Neo4j menjalankan SWRL reasoning atau membuat assertion hasPart secara otomatis.

### 7.3 Literal bertipe

| Datatype sumber | Properti / contoh | Tipe pada Neo4j |
| --- | --- | --- |
| xsd:dateTime | ns0__curriculumStartDate pada dua Curriculum | LOCAL DATETIME |
| xsd:boolean | ns2__isRuleEnabled pada Rule R1 | BOOLEAN |

Nilai tanggal yang diperiksa adalah 2022-08-01 00:00:00 dan 2020-08-01 00:00:00. Representasi LOCAL DATETIME tidak menyimpan informasi zona waktu. Boolean tersimpan sebagai Boolean native, bukan string. Temuan ini hanya berlaku untuk contoh datatype yang diperiksa.

## 8. Validasi formal sumber dan LPG

### 8.1 Pencocokan rdf:type (2.7A)

File sumber Turtle diparse menggunakan RDFLib. Graph sumber berisi 1.108 triple dan 475 triple rdf:type. Ekspor LPG berisi 475 pasangan subject–type.

| Bagian | Sumber Turtle | LPG CSV | Hasil |
| --- | --- | --- | --- |
| Total pasangan rdf:type | 475 | 475 | Jumlah sama |
| Subject bernama | 466 | 466 | 466 cocok persis; 0 hilang; 0 ekstra |
| Subject blank node | 9 | 9 | Jumlah dan distribusi tipe sama |

Distribusi tipe pada sembilan blank node juga sama: owl:Class (4), swrl:Imp (1), swrl:AtomList (2), dan swrl:IndividualPropertyAtom (2).

Hasil ini membuktikan pencocokan tepat untuk 466 subject bernama dan kesamaan distribusi tipe pada blank node. Identifier blank node RDFLib tidak dibandingkan langsung dengan identifier n10s; karena itu, pemeriksaan struktur blank node dilakukan terpisah.

### 8.2 Graph-isomorphism blank node (2.7B)

Perbandingan dilakukan menggunakan RDFLib terhadap 73 triple relationship yang melibatkan blank node pada sumber dan ekspor LPG.

| Pemeriksaan | Hasil |
| --- | --- |
| Triple terkait blank node pada sumber | 73 |
| Relationship terkait blank node pada LPG | 73 |
| Triple unik LPG | 73 |
| Triple canonical sumber dan LPG | 73 dan 73 |
| Triple sumber hilang | 0 |
| Triple ekstra di LPG | 0 |
| Graph isomorphism | True |

Distribusi predicate pada subset tersebut sama: rdf:first (24), rdf:rest (24), rdf:type (9), rdfs:domain (1), owl:equivalentClass (3), owl:oneOf (3), owl:unionOf (1), swrl:argument1 (2), swrl:argument2 (2), swrl:body (1), swrl:head (1), dan swrl:propertyPredicate (2).

Graph-isomorphism menunjukkan kesetaraan struktur meskipun identifier blank node berbeda. Validasi hanya mencakup relationship yang diekspor; literal yang disimpan sebagai properti node belum tercakup. Isomorphism tidak membuktikan reasoning OWL/SWRL.

### 8.3 Pencocokan menyeluruh literal/properti (2.7C)

Pencocokan menyeluruh semua nilai literal sumber dengan semua properti node LPG **tidak dilakukan**. Ini dicatat sebagai batasan verifikasi. Karena itu, tidak boleh diklaim seluruh datatype dan literal telah tervalidasi.

## 9. Matriks batasan mapping dan implikasi P2L/P2N

| Konstruksi | Temuan | Batas kesimpulan | Implikasi refactoring |
| --- | --- | --- | --- |
| rdf:type named subjects | 466 pasangan cocok | Tidak membuktikan reasoning | Pertahankan URI dan tipe yang dibutuhkan query |
| rdf:type blank nodes | 9 pasangan; distribusi tipe sama | ID belum dibandingkan langsung | Jangan menggabungkan blank node hanya karena label sama |
| Class/property declaration | Node Resource dengan label OWL | Label bukan aturan validasi otomatis | Bedakan metadata TBox/RBox dari instance |
| Domain/range/inverse/subproperty/equivalentClass | Metadata relationship dapat ditelusuri | Tidak membuktikan inferensi otomatis | Pertahankan metadata bila diperlukan CQ/provenance |
| oneOf/unionOf/RDF List | List, anggota, urutan, rdf:nil dapat ditelusuri | Tidak berarti semantik ditegakkan Neo4j | Pertahankan anggota, pemilik, urutan, dan provenance |
| Literal bertipe | dateTime dan boolean diuji | Hanya contoh tertentu | Validasi datatype yang benar-benar dipakai |
| SWRL R1 | Rule dan komponennya teramati | Tidak membuktikan eksekusi rule | Perlakukan sebagai struktur/metadata sampai executor rule terpisah tersedia |

## 10. Kesimpulan Tahap 2

Pemeriksaan menunjukkan bahwa banyak struktur RDF/OWL OBC-ONTO dapat ditelusuri pada LPG hasil n10s. Validasi RDFLib menemukan 475 pasangan rdf:type pada sumber dan LPG; seluruh 466 pasangan named subjects cocok persis, sedangkan sembilan blank node memiliki jumlah dan distribusi tipe yang sama. Graph-isomorphism pada 73 triple terkait blank node menghasilkan kecocokan penuh pada subset yang dibandingkan.

Metadata domain, range, inverse, subproperty, equivalentClass, struktur oneOf/unionOf, RDF List, dan SWRL R1 dapat ditelusuri sesuai hasil pemeriksaan. Contoh xsd:dateTime dan xsd:boolean juga dipetakan ke tipe Neo4j yang sesuai pada kasus yang diuji.

**Preservasi struktur bukan eksekusi semantik.** Keberadaan relationship schema, ekspresi OWL, atau SWRL di graph tidak membuktikan Neo4j menjalankan reasoning atau menghasilkan fakta baru secara otomatis.

Validasi 2.7C untuk seluruh literal/properti tidak dilakukan. Kesimpulan literal dibatasi pada dua datatype yang diperiksa. Dengan batasan tersebut, Tahap 2 dinyatakan cukup untuk menjadi dasar perancangan P2L/P2N. Graph tidak diubah dan belum ada transformasi P2L/P2N.

Implikasi utama untuk tahap berikutnya adalah mempertahankan identitas URI, tipe resource, metadata schema yang relevan, blank node/RDF List yang masih memiliki dependensi, dan tipe literal yang diperlukan CQ. Setiap penyederhanaan perlu memiliki aturan eksplisit dan alasan berbasis kebutuhan query.

**Status:** selesai untuk tujuan perancangan P2L/P2N; 2.7C dicatat sebagai batasan verifikasi.
