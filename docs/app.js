// Semua spek peta, scatter dan bar datang SUDAH JADI dari src/export_web.py,
// yang memanggil fungsi sajikan.py yang sama dipakai dashboard Streamlit (62
// tes). Hanya spek tren yang dibangun di sini, karena kombinasi daerah yang
// dipilih pengguna (sampai C(35,5)) tidak mungkin di-precompute semua — logic
// di bawah ini sengaja dibuat seidentik mungkin dengan spek_tren() di
// src/sajikan.py.

const TAHUN_AWAL_GLOBAL = 2017;

async function getJSON(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`Gagal memuat ${path}`);
  return res.json();
}

function parseCSV(text) {
  const [headerLine, ...lines] = text.trim().split("\n");
  const headers = headerLine.split(",");
  return lines.filter(Boolean).map((line) => {
    const cells = line.split(",");
    const row = {};
    headers.forEach((h, i) => {
      const v = cells[i];
      row[h] = v === "" || v === undefined ? null : (isNaN(v) ? v : Number(v));
    });
    return row;
  });
}

(async function init() {
  let petaMeta, metaTren, ringkasan, panel, hasilHtmlRows;
  try {
    [petaMeta, metaTren, ringkasan] = await Promise.all([
      getJSON("data/peta_meta.json"),
      getJSON("data/meta_tren.json"),
      getJSON("data/ringkasan.json"),
    ]);
    const panelText = await (await fetch("data/panel.csv")).text();
    panel = parseCSV(panelText);
  } catch (e) {
    document.querySelector("main").innerHTML =
      `<p style="color:#e34948">Data belum ada. Jalankan <code>python src/export_web.py</code> ` +
      `lalu buka halaman ini lewat <code>python -m http.server</code> (bukan dobel-klik file).</p>`;
    return;
  }

  document.getElementById("heroCaption").textContent =
    `${ringkasan.jumlah_wilayah} kabupaten/kota Jawa Tengah, ${ringkasan.tahun_awal}–` +
    `${ringkasan.tahun_akhir} · sumber: BPS Provinsi Jawa Tengah`;

  document.getElementById("caveatList").innerHTML = `
    <li><strong>Ini deskriptif, bukan kausal.</strong> UMK ditetapkan dengan
      mempertimbangkan kondisi ekonomi daerah, sehingga UMK dan penyerapan
      tenaga kerja sama-sama dipengaruhi faktor yang sama. Pola di sini
      <strong>tidak boleh</strong> dibaca sebagai "UMK menyebabkan perubahan
      pengangguran".</li>
    <li><strong>Pola provinsi hampir tidak ada.</strong> Hubungan lintas daerah
      antara pertumbuhan UMK riil dan perubahan TPT hanya menjelaskan
      <strong>1,7%</strong> variasinya. Jadi "menyimpang" di sini berarti
      <em>perubahan TPT-nya jauh dari rata-rata provinsi</em> — bukan
      menyimpang dari suatu hubungan, karena hubungan itu terlalu lemah untuk
      disimpangi.</li>
    <li><strong>TPT dari survei sampel.</strong> Perubahan di bawah
      <strong>${ringkasan.ambang_kebisingan_pp} poin persen</strong> tidak
      dapat dibedakan dari galat sampel Sakernas, dan digambar di pita kuning.
      Daerah di dalam pita tidak dibahas sebagai temuan.</li>
    <li><strong>TPT turun belum tentu kabar baik.</strong> TPT bisa turun
      karena orang berhenti mencari kerja. Karena itu TPAK selalu ditampilkan
      berdampingan.</li>
    <li><strong>Satu nilai dikoreksi.</strong> UMK Kabupaten Klaten 2024
      memakai SK Gubernur 561/57 Th 2023 (Rp 2.244.012), bukan tabel BPS
      (Rp 2.224.012) yang tidak konsisten dengan angka BPS 2025-nya sendiri.</li>
    <li><strong>2020–2021 terdistorsi pandemi</strong> dan diarsir merah di
      setiap grafik tren.</li>
  `;

  // ---------------------------------------------------------------- Peta --
  const selVar = document.getElementById("selVar");
  const tahunSlider = document.getElementById("tahunSlider");
  const tahunVal = document.getElementById("tahunVal");

  Object.entries(petaMeta).forEach(([v, info]) => selVar.add(new Option(info.label, v)));

  function refreshTahunSlider() {
    const info = petaMeta[selVar.value];
    tahunSlider.min = 0;
    tahunSlider.max = info.tahun.length - 1;
    tahunSlider.value = info.tahun.length - 1;
    tahunVal.textContent = info.tahun[info.tahun.length - 1];
  }

  async function renderPeta() {
    const info = petaMeta[selVar.value];
    const tahun = info.tahun[Number(tahunSlider.value)];
    tahunVal.textContent = tahun;
    document.getElementById("petaCaption").textContent =
      info.tugas === "polaritas"
        ? "Skala biru–merah dengan abu-abu tepat di nol: abu-abu berarti tidak ada perubahan, bukan perubahan sedang."
        : "Skala satu warna, terang ke gelap: makin gelap makin besar.";
    const chartPeta = document.getElementById("chartPeta");
    chartPeta.classList.add("is-loading");
    const spek = await getJSON(`data/peta/${selVar.value}_${tahun}.json`);
    await vegaEmbed("#chartPeta", spek, { actions: false });
    chartPeta.classList.remove("is-loading");

    const semuaTahun = [...new Set(panel.map((r) => r.tahun))].sort();
    const kurang = semuaTahun.filter((t) => !info.tahun.includes(t));
    document.getElementById("petaKurang").textContent = kurang.length
      ? `Tahun tanpa data untuk variabel ini: ${kurang.join(", ")}.`
      : "";
  }

  selVar.addEventListener("change", () => { refreshTahunSlider(); renderPeta(); });
  tahunSlider.addEventListener("input", renderPeta);
  refreshTahunSlider();
  renderPeta();

  // ---------------------------------------------------------- Tren ------
  const picker = document.getElementById("daerahPicker");
  const defaultDaerah = metaTren.semua_daerah.includes("Kota Semarang")
    ? ["Kota Semarang", "Kabupaten Klaten"]
    : metaTren.semua_daerah.slice(0, 2);

  metaTren.semua_daerah.forEach((d) => {
    const label = document.createElement("label");
    const checked = defaultDaerah.includes(d);
    if (checked) label.classList.add("checked");
    label.innerHTML = `<input type="checkbox" value="${d}" ${checked ? "checked" : ""}> ${d}`;
    picker.appendChild(label);
  });

  function singkat(nama) {
    return nama.replace("Kabupaten ", "Kab. ");
  }

  function warnaSeri(daerah) {
    const d = [...daerah].sort();
    const map = {};
    d.forEach((x, i) => { map[x] = metaTren.seri[i]; });
    return map;
  }

  function spekTren(daerah, variabel, label, satuan) {
    const warna = warnaSeri(daerah);
    const domain = [...daerah].sort();
    const rentang = domain.map((x) => warna[x]);
    const data = panel.filter((r) => daerah.includes(r.nama_wilayah) && r[variabel] !== null);

    const akhirPerDaerah = {};
    data.forEach((r) => {
      if (!akhirPerDaerah[r.nama_wilayah] || r.tahun > akhirPerDaerah[r.nama_wilayah].tahun) {
        akhirPerDaerah[r.nama_wilayah] = r;
      }
    });
    const labelData = Object.values(akhirPerDaerah).map((r) => ({ ...r, label: singkat(r.nama_wilayah) }));

    const skalaX = { domain: [metaTren.tahun_awal - 0.3, metaTren.tahun_akhir + 2.0], nice: false, zero: false };

    return {
      $schema: "https://vega.github.io/schema/vega-lite/v5.json",
      title: { text: `${label} (${satuan})`, anchor: "start", fontSize: 13, fontWeight: 600, color: "#0b0b0b" },
      width: "container", height: 360,
      config: {
        view: { stroke: null },
        axis: { labelColor: "#52514e", titleColor: "#52514e", gridColor: "#e8e8e4",
                domainColor: "#d5d5d0", tickColor: "#d5d5d0", labelFontSize: 10, titleFontSize: 11 },
        legend: { labelColor: "#52514e", titleColor: "#52514e", labelFontSize: 10, titleFontSize: 11 },
      },
      layer: [
        {
          data: { values: [{ mulai: 2019.5, akhir: 2021.5 }] },
          mark: { type: "rect", fill: "#e34948", opacity: 0.07 },
          encoding: {
            x: { field: "mulai", type: "quantitative", scale: skalaX },
            x2: { field: "akhir" },
          },
        },
        {
          data: { values: data },
          mark: { type: "line", strokeWidth: 2, point: { size: 45 } },
          encoding: {
            x: { field: "tahun", type: "quantitative",
                 axis: { format: "d", title: "tahun",
                         values: Array.from({ length: metaTren.tahun_akhir - metaTren.tahun_awal + 1 },
                                             (_, i) => metaTren.tahun_awal + i) },
                 scale: skalaX },
            y: { field: variabel, type: "quantitative", axis: { title: satuan }, scale: { zero: false } },
            color: { field: "nama_wilayah", type: "nominal",
                     scale: { domain, range: rentang },
                     legend: daerah.length > 1 ? { title: "Daerah", orient: "top", columns: 2 } : null },
            tooltip: [
              { field: "nama_wilayah", type: "nominal", title: "Daerah" },
              { field: "tahun", type: "quantitative", format: "d" },
              { field: variabel, type: "quantitative", title: label, format: ",.2f" },
            ],
          },
        },
        {
          data: { values: labelData },
          mark: { type: "text", align: "left", dx: 7, fontSize: 10, fontWeight: 500 },
          encoding: {
            x: { field: "tahun", type: "quantitative", scale: skalaX },
            y: { field: variabel, type: "quantitative", scale: { zero: false } },
            text: { field: "label", type: "nominal" },
            color: { field: "nama_wilayah", type: "nominal", scale: { domain, range: rentang }, legend: null },
          },
        },
      ],
    };
  }

  function renderTren() {
    const daerah = [...picker.querySelectorAll("input:checked")].map((i) => i.value);
    const trenCharts = document.getElementById("trenCharts");
    if (!daerah.length) {
      trenCharts.innerHTML = '<p class="caption">Pilih setidaknya satu daerah.</p>';
      return;
    }
    trenCharts.innerHTML = `
      <p class="caption"><strong>Tiga grafik terpisah, bukan satu grafik dua sumbu:</strong>
      grafik dua sumbu Y bisa dibuat menunjukkan hubungan apa pun hanya dengan menggeser
      salah satu skalanya.</p>
      <div id="trenUmk" class="chart"></div>
      <div id="trenTpt" class="chart"></div>
      <div id="trenTpak" class="chart"></div>
      <p class="caption">Baca TPT dan TPAK bersama. TPT yang turun bersamaan dengan TPAK yang
      turun berarti orang berhenti mencari kerja, bukan mendapat pekerjaan — itu bukan perbaikan.</p>
    `;
    vegaEmbed("#trenUmk", spekTren(daerah, "umk_riil", "UMK riil", `Rp/bulan, harga ${metaTren.tahun_awal}`), { actions: false });
    vegaEmbed("#trenTpt", spekTren(daerah, "tpt", "Tingkat Pengangguran Terbuka", "%"), { actions: false });
    vegaEmbed("#trenTpak", spekTren(daerah, "tpak", "Tingkat Partisipasi Angkatan Kerja", "%"), { actions: false });
  }

  picker.addEventListener("change", (e) => {
    const checked = picker.querySelectorAll("input:checked");
    if (checked.length > metaTren.maks_seri) {
      e.target.checked = false;
      return;
    }
    e.target.closest("label").classList.toggle("checked", e.target.checked);
    renderTren();
  });
  renderTren();

  // --------------------------------------------------------- Ubah -------
  document.getElementById("metrikUbah").innerHTML = `
    <div class="metric-card"><div class="label">Daerah dianalisis</div><div class="value">${ringkasan.jumlah_wilayah}</div></div>
    <div class="metric-card"><div class="label">Menyimpang</div><div class="value">${ringkasan.n_simpang}</div></div>
    <div class="metric-card"><div class="label">Di zona kebisingan</div><div class="value">${ringkasan.n_bising}</div></div>
  `;
  document.getElementById("chartScatter").classList.add("is-loading");
  getJSON("data/scatter.json").then((spek) => {
    document.getElementById("chartScatter").classList.remove("is-loading");
    vegaEmbed("#chartScatter", spek, { actions: false });
  });

  const selBar = document.getElementById("selBar");
  function renderBar() {
    const chartBar = document.getElementById("chartBar");
    chartBar.classList.add("is-loading");
    getJSON(`data/bar_${selBar.value}.json`).then((spek) => {
      chartBar.classList.remove("is-loading");
      vegaEmbed("#chartBar", spek, { actions: false });
    });
  }
  selBar.addEventListener("change", renderBar);
  renderBar();

  // --------------------------------------------------------- Tabel ------
  document.getElementById("unduhHasil").href = "data/hasil_outlier.csv";
  document.getElementById("unduhPanel").href = "data/panel.csv";

  function tableHTML(rows) {
    if (!rows.length) return "<p>Tidak ada data.</p>";
    const cols = Object.keys(rows[0]);
    const head = cols.map((c) => `<th>${c}</th>`).join("");
    const body = rows.map((r) => `<tr>${cols.map((c) => `<td>${r[c] ?? ""}</td>`).join("")}</tr>`).join("");
    return `<table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
  }

  getJSON("data/tabel_hasil.json").then((rows) => {
    document.getElementById("tabelHasil").innerHTML = tableHTML(rows);
  });
  document.getElementById("tabelPanel").innerHTML = tableHTML(panel);
})();

// --- Polish: fade-in panel saat discroll ke posisinya ---
document.querySelectorAll(".panel").forEach((el) => {
  const io = new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) { el.classList.add("in-view"); io.disconnect(); }
  }, { threshold: 0.1 });
  io.observe(el);
});
