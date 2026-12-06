## Ringkasan Tahap 2 — Analisis Mapping Neosemantics

Tahap 2 bertujuan mengetahui **sejauh mana struktur RDF/OWL dari ontology OBC-ONTO tetap dapat ditelusuri setelah diimpor ke Neo4j menggunakan Neosemantics (n10s)**.

Analisis ini penting agar rancangan P2L/P2N pada tahap berikutnya tidak menghilangkan informasi atau struktur ontology yang masih diperlukan. Fokusnya adalah memeriksa hasil representasi, bukan menjalankan optimasi query.

## Apa yang dianalisis?

## Empat aturan dasar mapping Neosemantics (n10s)

Sebelum membahas hasil pemeriksaan RDF/OWL yang lebih khusus, perlu dijelaskan empat aturan dasar yang digunakan untuk membaca hasil mapping n10s pada dataset dan konfigurasi penelitian ini:

1. **Resource RDF menjadi node.** Resource yang memiliki URI, baik sebagai subject maupun object, direpresentasikan sebagai node di Neo4j. URI-nya disimpan pada property `uri`. Blank node juga dapat direpresentasikan sebagai node.
2. **Literal menjadi property pada node.** Jika object dari suatu triple berupa literal (misalnya teks, angka, tanggal, atau boolean), nilainya disimpan sebagai property pada node subject. Contoh: nama mata kuliah atau jumlah kredit.
3. **Object berupa resource menjadi relationship.** Jika object dari suatu triple merupakan resource lain, hubungan tersebut direpresentasikan sebagai relationship antara node subject dan node object.
4. **`rdf:type` direpresentasikan sebagai label sekaligus relationship.** Dengan konfigurasi `handleRDFTypes = LABELS_AND_NODES`, tipe resource ditampilkan sebagai label pada node dan juga dipertahankan dalam bentuk relationship `rdf__type`.

Keempat aturan ini merupakan dasar untuk memahami bagaimana triple RDF berubah menjadi elemen LPG. Aturan tersebut menjelaskan **bentuk representasi hasil mapping**, bukan aturan P2L/P2N dan bukan bukti bahwa reasoning RDF/OWL otomatis dijalankan oleh Neo4j.

Pemeriksaan dilakukan dengan membandingkan ontology sumber `OBC-ONTO.ttl` dengan LPG hasil import pada Tahap 1. Analisis mencakup:

- Cara resource, literal, relationship, dan tipe RDF direpresentasikan.
- Metadata schema seperti `domain`, `range`, `inverseOf`, dan `subPropertyOf`.
- Konstruksi OWL seperti `equivalentClass`, `unionOf`, dan `oneOf`.
- Struktur blank node, RDF List, dan rule SWRL.
- Contoh literal bertipe, seperti tanggal dan boolean.

Pada tahap ini graph Neo4j tidak diubah dan P2L/P2N belum diterapkan. Analisis menggunakan file ontology `OBC-ONTO.ttl`.

## Hasil utama

### 1. Struktur RDF/OWL dapat ditelusuri pada LPG

Berbagai konstruksi dari sumber ditemukan dalam bentuk node, label, relationship, property, blank node, dan RDF List. Contohnya, deklarasi kelas dan property direpresentasikan sebagai resource; literal disimpan sebagai property node; sedangkan hubungan antar-resource direpresentasikan sebagai relationship.

### 2. Validasi tipe resource menunjukkan kecocokan

Dari 475 pasangan `rdf:type` pada sumber Turtle dan 475 pasangan pada ekspor LPG:

- Seluruh 466 pasangan dengan subject bernama cocok persis.
- Sembilan pasangan dengan subject blank node memiliki jumlah dan distribusi tipe yang sama.
- Tidak ditemukan pasangan bernama yang hilang atau ekstra.

### 3. Struktur blank node cocok secara isomorfik

Pemeriksaan terhadap 73 triple yang melibatkan blank node menunjukkan kecocokan struktur antara sumber dan LPG: tidak ada triple yang hilang maupun ekstra pada subset yang dibandingkan.

Hasil ini mendukung bahwa struktur seperti RDF List dan konstruksi OWL/SWRL yang tercakup dalam pemeriksaan tetap terwakili di LPG, meskipun identifier blank node tidak harus sama.

### 4. Metadata dan konstruksi ontology dapat diperiksa

Relationship untuk `domain`, `range`, `inverseOf`, `subPropertyOf`, dan `equivalentClass` dapat ditelusuri dan konsisten dengan deklarasi sumber yang diperiksa. Anggota `unionOf` dan tiga enumerasi `oneOf` (18 anggota) juga dapat ditelusuri melalui struktur RDF List.

Struktur rule SWRL R1—termasuk body, head, atom, predicate, dan argumennya—juga terlihat pada LPG.

### 5. Contoh literal bertipe dipetakan ke tipe Neo4j

Dua contoh yang diperiksa menunjukkan bahwa:

- `xsd:dateTime` direpresentasikan sebagai `LOCAL DATETIME`.
- `xsd:boolean` direpresentasikan sebagai `BOOLEAN`.

Pemeriksaan ini hanya mencakup contoh datatype tersebut, bukan seluruh nilai literal pada ontology.

## Hal penting dalam interpretasi

**Terpeliharanya struktur RDF/OWL tidak berarti Neo4j otomatis menjalankan penalaran (reasoning) RDF/OWL/SWRL.**

Sebagai contoh, relationship `inverseOf` yang tersimpan di graph tidak otomatis membuktikan bahwa relationship antar-individu dibalik. Demikian pula, struktur SWRL yang terlihat tidak membuktikan rule tersebut dieksekusi untuk menghasilkan fakta baru.

Dengan demikian, hasil Tahap 2 menunjukkan preservasi representasi struktur yang diperiksa, bukan pelaksanaan seluruh semantik formal ontology oleh Neo4j.

## Kesimpulan Tahap 2

**Tahap 2 selesai dan hasilnya cukup untuk menjadi dasar perancangan P2L/P2N.** Pemeriksaan menunjukkan bahwa struktur RDF/OWL yang menjadi fokus analisis dapat ditelusuri pada LPG hasil mapping n10s. Validasi formal terhadap `rdf:type` dan struktur blank node memperkuat temuan tersebut.

Temuan ini memberikan batasan yang perlu diperhatikan saat melakukan refactoring: identitas URI, tipe resource, metadata schema, blank node, RDF List, dan literal yang relevan tidak boleh dihilangkan tanpa mempertimbangkan kebutuhan dan dampaknya.

Tahap ini belum mengubah graph, belum menerapkan P2L/P2N, dan belum mengukur peningkatan performa query.

## Kelanjutan penelitian

Tahap berikutnya adalah **Tahap 3 — Perancangan Aturan P2L/P2N**. Hasil analisis Tahap 2 digunakan untuk merancang aturan transformasi yang selektif: menentukan data yang layak diubah menjadi label (P2L), menjadi node (P2N), atau tetap sebagai property biasa.

Pemilihan transformasi perlu memiliki alasan berdasarkan makna data dan kebutuhan query (Competency Questions/CQ), sekaligus menjaga informasi yang diperlukan dari ontology.

Dokumentasi teknis, query, tabel pemeriksaan, dan hasil validasi terperinci tersedia pada halaman induk Tahap 2 — Analisis Mapping Neosemantics.
