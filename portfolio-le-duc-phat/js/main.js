/* ============================================================
   Interactive behaviors for Digital Portfolio — Lê Đức Phát
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {
  // 1. Mobile Navigation Toggle
  const menuBtn = document.querySelector('.menu-toggle');
  const navLinks = document.querySelector('.nav-links');
  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', () => {
      navLinks.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', navLinks.classList.contains('open'));
    });
  }

  // 2. Project Category Filter (du-an.html)
  const filterBtns = document.querySelectorAll('.filter-btn');
  const projectArticles = document.querySelectorAll('.project-article');
  if (filterBtns.length && projectArticles.length) {
    filterBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        filterBtns.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const cat = btn.dataset.filter;
        projectArticles.forEach((article) => {
          if (cat === 'all' || article.dataset.category === cat) {
            article.classList.remove('hidden');
          } else {
            article.classList.add('hidden');
          }
        });
      });
    });
  }

  // 3. B2 Source Rating Filter (Cao / Trung bình / Thấp)
  const ratingBtns = document.querySelectorAll('[data-rating-filter]');
  const sourceRows = document.querySelectorAll('#b2-sources-table tbody tr');
  if (ratingBtns.length && sourceRows.length) {
    ratingBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        ratingBtns.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const level = btn.dataset.ratingFilter;
        sourceRows.forEach((row) => {
          row.style.display = (level === 'all' || row.dataset.rating === level) ? '' : 'none';
        });
      });
    });
  }

  // 4. B3 Prompt Comparison Tabs
  const tabBtns = document.querySelectorAll('.tab-btn');
  if (tabBtns.length) {
    tabBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const group = btn.closest('.tabs-container');
        if (!group) return;
        group.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
        group.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
        btn.classList.add('active');
        const target = group.querySelector('#' + btn.dataset.tab);
        if (target) target.classList.add('active');
      });
    });
  }

  // 5. Lightbox for All Zoomable Images
  const zoomables = Array.from(document.querySelectorAll('[data-lightbox]'));
  if (zoomables.length) {
    const lb = document.createElement('div');
    lb.className = 'lightbox';
    lb.innerHTML = `
      <button class="lightbox-close" aria-label="Đóng">&times;</button>
      <button class="lightbox-nav lightbox-prev" aria-label="Ảnh trước">&#8249;</button>
      <div class="lightbox-inner">
        <img src="" alt="" />
        <div class="lightbox-caption"></div>
      </div>
      <button class="lightbox-nav lightbox-next" aria-label="Ảnh sau">&#8250;</button>
    `;
    document.body.appendChild(lb);

    const lbImg = lb.querySelector('img');
    const lbCap = lb.querySelector('.lightbox-caption');
    let currentIdx = 0;

    function showLightbox(idx) {
      currentIdx = (idx + zoomables.length) % zoomables.length;
      const el = zoomables[currentIdx];
      const img = el.tagName === 'IMG' ? el : el.querySelector('img');
      const cap = el.dataset.caption || (el.querySelector('figcaption')?.textContent || img.alt || '');
      lbImg.src = img.src;
      lbImg.alt = img.alt;
      lbCap.textContent = cap;
      lb.classList.add('open');
      document.body.style.overflow = 'hidden';
    }

    function closeLightbox() {
      lb.classList.remove('open');
      document.body.style.overflow = '';
    }

    zoomables.forEach((el, idx) => {
      el.addEventListener('click', () => showLightbox(idx));
    });

    lb.querySelector('.lightbox-close').addEventListener('click', closeLightbox);
    lb.querySelector('.lightbox-prev').addEventListener('click', () => showLightbox(currentIdx - 1));
    lb.querySelector('.lightbox-next').addEventListener('click', () => showLightbox(currentIdx + 1));
    lb.addEventListener('click', (e) => {
      if (e.target === lb) closeLightbox();
    });
    document.addEventListener('keydown', (e) => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft') showLightbox(currentIdx - 1);
      if (e.key === 'ArrowRight') showLightbox(currentIdx + 1);
    });
  }

  // 6. Active TOC Scroll Spy (du-an.html)
  const tocLinks = document.querySelectorAll('.toc-list a');
  if (tocLinks.length && projectArticles.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = entry.target.id;
            tocLinks.forEach((link) => {
              link.classList.toggle('active', link.getAttribute('href') === '#' + id);
            });
          }
        });
      },
      { rootMargin: '-18% 0px -68% 0px' }
    );
    projectArticles.forEach((art) => observer.observe(art));
  }
});
