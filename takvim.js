// Fısıltı kutlama takvimi. Görsel: kutlama/AD.jpg  Yazı (isteğe bağlı): kutlama/AD.txt
(function () {
  // [ad, ilk gün, son gün, başlık] — Diyanet 2027. Her yıl yeni satır eklenir.
  var GUNLER = [
    ['mirackandili','2027-01-04','2027-01-04','Miraç Kandiliniz mübarek olsun'],
    ['beratkandili','2027-01-22','2027-01-22','Berat Kandiliniz mübarek olsun'],
    ['ramazan','2027-02-08','2027-02-08','Hoş geldin Ramazan'],
    ['kadirgecesi','2027-03-05','2027-03-05','Kadir Geceniz mübarek olsun'],
    ['ramazanbayrami','2027-03-09','2027-03-11','Ramazan Bayramınız mübarek olsun'],
    ['kurbanbayrami','2027-05-16','2027-05-19','Kurban Bayramınız mübarek olsun'],
    ['hicriyilbasi','2027-06-06','2027-06-06','Hicrî yeni yılınız mübarek olsun'],
    ['asure','2027-06-15','2027-06-15','Aşure Gününüz mübarek olsun'],
    ['mevlidkandili','2027-08-13','2027-08-13','Mevlid Kandiliniz mübarek olsun'],
    ['ucaylar','2027-11-29','2027-11-29','Üç aylarınız mübarek olsun'],
    ['regaibkandili','2027-12-02','2027-12-02','Regaib Kandiliniz mübarek olsun'],
    ['mirackandili','2027-12-24','2027-12-24','Miraç Kandiliniz mübarek olsun']
  ];
  function gunEkle(g, n) {
    var d = new Date(g + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n);
    return d.toISOString().slice(0, 10);
  }
  // Deneme: adresin sonuna ?tarih=2027-03-08
  var deneme = new URLSearchParams(location.search).get('tarih');
  var tr = new Date(Date.now() + 3 * 3600000).toISOString(); // Türkiye saati
  var bugun = deneme || tr.slice(0, 10);
  var saat = deneme ? 20 : +tr.slice(11, 13);

  var secim = GUNLER.find(function (g) { return bugun >= gunEkle(g[1], -1) && bugun <= g[2]; });
  var hafta = new Date(bugun + 'T12:00:00Z').getUTCDay();
  if (!secim && (hafta === 5 || (hafta === 4 && saat >= 18))) secim = ['cuma', '', '', 'Hayırlı Cumalar'];
  if (!secim) return;

  var ad = secim[0];
  function goster(gorselVar) {
    if (!gorselVar && !deneme) return; // görsel yoksa site normal kalır
    var kutu = document.createElement('section');
    kutu.style.cssText = 'margin:0 0 24px;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--panel);text-align:center';
    if (gorselVar) { img.style.cssText = 'display:block;width:100%;max-height:70vh;object-fit:contain'; img.alt = secim[3]; kutu.appendChild(img); }
    var h = document.createElement('h2'); h.textContent = secim[3];
    h.style.cssText = 'color:var(--gold);margin:16px';
    var p = document.createElement('p'); p.style.cssText = 'white-space:pre-line;margin:0 16px 16px';
    var b = document.createElement('button'); b.textContent = 'Paylaş';
    b.style.cssText = 'margin:0 0 18px;padding:10px 24px;border-radius:10px;border:1px solid var(--line);background:none;color:var(--gold);font:inherit;cursor:pointer';
    b.onclick = function () {
      var v = { title: secim[3], text: secim[3], url: location.origin };
      if (navigator.share) navigator.share(v).catch(function () {});
      else navigator.clipboard.writeText(v.text + ' ' + v.url).then(function () { b.textContent = 'Kopyalandı'; });
    };
    kutu.append(h, p, b);
    var ana = document.querySelector('main');
    ana.parentNode.insertBefore(kutu, ana);
    fetch('kutlama/' + ad + '.txt').then(function (r) { return r.ok ? r.text() : ''; })
      .then(function (t) { p.textContent = t; }).catch(function () {});
  }
  var img = new Image();
  img.onload = function () { goster(true); };
  img.onerror = function () { goster(false); };
  img.src = 'kutlama/' + ad + '.jpg';
})();
