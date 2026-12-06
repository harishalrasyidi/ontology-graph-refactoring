# Ringkasan Tahap 1 — Baseline Neosemantics

## Tujuan tahap

Tahap 1 dilakukan untuk memperoleh **kondisi awal (baseline) hasil pemetaan ontology OBC-ONTO dari RDF/Turtle ke Labeled Property Graph (LPG) menggunakan Neosemantics (n10s)**.

Baseline ini menjadi titik pembanding sebelum mekanisme refactoring P2L (Property-to-Label) dan P2N (Property-to-Node) diterapkan. Dengan adanya baseline, perubahan struktur graph pada tahap berikutnya dapat ditelusuri dan dievaluasi berdasarkan kondisi awal yang jelas.

## Apa yang dilakukan?

Ontology `OBC-ONTO.ttl` diimpor ke Neo4j menggunakan Neosemantics. Pada tahap ini:

- Neosemantics digunakan sebagai mekanisme mapping RDF ke LPG.
- Konfigurasi n10s yang sudah aktif diperiksa dan dicatat; tidak diubah sebelum import.
- Import dilakukan hanya terhadap file ontology `OBC-ONTO.ttl`. File instance `OBC-ONTO-Instance.ttl` belum disertakan.
- Belum ada penerapan refactoring P2L maupun P2N.

Lingkungan pengujian menggunakan Neo4j Enterprise 2026.08.1 dan Neosemantics 2025.06.1.

## Hasil baseline

Import menghasilkan graph dengan ringkasan berikut:

| Aspek | Hasil |
| --- | --- |
| Total node | 321 |
| Total relationship | 797 |
| Jenis label node | 31 |
| Jenis relationship | 28 |
| Relationship `rdf:type` | 475 |
| Target kelas berbeda pada relationship `rdf:type` | 28 |

Total 321 node mencakup dua node konfigurasi internal Neosemantics, sehingga tidak seluruhnya merupakan entitas domain OBC-ONTO. Satu node juga dapat memiliki lebih dari satu label; karena itu, jumlah distribusi label tidak dapat dijumlahkan untuk memperoleh total node.

## Bagaimana ontology direpresentasikan di LPG?

Pemeriksaan terhadap node, property, dan relationship menunjukkan pola mapping berikut:

1. **Resource RDF menjadi node.** URI resource disimpan sebagai property `uri`.
2. **Literal menjadi property node.** Contohnya, informasi nama mata kuliah, semester, dan kredit disimpan sebagai property seperti `ns0__courseName`, `ns0__semester`, dan `ns0__credit`.
3. **Relasi antar-resource menjadi relationship.** Contohnya, `ns0__hasPLO` menghubungkan Course dengan Program Learning Outcome.
4. **Tipe individu direpresentasikan melalui label dan relationship `rdf__type`.** Hal ini sesuai dengan konfigurasi `handleRDFTypes = LABELS_AND_NODES`.
5. **Struktur RDF List tetap tampak dalam graph.** Struktur ini direpresentasikan menggunakan node dan relationship seperti `rdf__first` dan `rdf__rest`, antara lain pada konstruksi ontology seperti `owl__oneOf` dan `owl__unionOf`.

Secara umum, hasil pemeriksaan memperlihatkan bahwa n10s telah membentuk struktur LPG yang memuat node, label, property, relationship, serta struktur list dari sumber RDF yang diuji.

## Kesimpulan Tahap 1

**Tahap 1 berhasil menghasilkan baseline LPG OBC-ONTO melalui Neosemantics.** Struktur hasil import telah diperiksa pada tingkat jumlah node dan relationship, distribusi label, property node, sampel relationship, serta representasi RDF List.

Baseline ini menunjukkan bagaimana Neosemantics merepresentasikan ontology OBC-ONTO sebelum refactoring dilakukan. Dengan demikian, hasilnya dapat digunakan sebagai dasar untuk menganalisis bagian mapping yang perlu diperhatikan dan merancang refactoring pada tahap selanjutnya.

Penting dicatat bahwa **Tahap 1 belum melakukan atau membuktikan optimasi P2L/P2N**. Tahap ini berfungsi sebagai kondisi awal dan bukti empiris hasil mapping.

## Kelanjutan penelitian

Tahap berikutnya adalah **Tahap 2 — Analisis Mapping Neosemantics**. Fokusnya bukan mengulang import, melainkan menganalisis bagaimana konstruksi RDF/OWL direpresentasikan oleh n10s, memahami batasan atau kondisi khusus mapping, dan menentukan implikasinya terhadap rancangan P2L/P2N.

Dokumentasi teknis, query pemeriksaan, distribusi lengkap, dan prosedur import tetap tersedia pada halaman Tahap 1 — Baseline Neosemantics: Hasil Verifikasi Awal.
