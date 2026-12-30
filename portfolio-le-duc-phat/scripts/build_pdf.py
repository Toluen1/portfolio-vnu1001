from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"C:\Users\letho\.gemini\antigravity\scratch\portfolio-le-duc-phat")
PRINT_HTML = ROOT / "print-portfolio.html"
OUT_PDF = ROOT / "Portfolio_LeDucPhat_26000576.pdf"
SCREENSHOT_DIR = ROOT / "scripts" / "verify_shots"
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    with sync_playwright() as p:
        # Use installed Chrome so we don't depend on Playwright browser downloads
        browser = p.chromium.launch(
            executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            headless=True,
            args=["--disable-gpu", "--no-sandbox"],
        )
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        # 1. Generate high-precision archival A4 PDF
        page.goto(PRINT_HTML.as_uri(), wait_until="load", timeout=15000)
        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=True,
            header_template=(
                '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7.5pt;color:#64748b;'
                'width:100%;padding:0 15mm;display:flex;justify-content:space-between;">'
                '<span>Portfolio Cá nhân — Lê Đức Phát (MSSV: 26000576)</span>'
                '<span>Học phần: VNU1001_QHT14</span>'
                '</div>'
            ),
            footer_template=(
                '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:7.5pt;color:#64748b;'
                'width:100%;padding:0 15mm;display:flex;justify-content:space-between;">'
                '<span>Nhập môn Công nghệ số &amp; Ứng dụng Trí tuệ nhân tạo</span>'
                '<span>Trang <span class="pageNumber"></span> / <span class="totalPages"></span></span>'
                '</div>'
            ),
        )
        print(f"PDF generated: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

        # 2. Capture verification screenshots of the 3 website pages
        # Block Google Fonts so offline/fast screenshot doesn't stall
        page.route("**://fonts.googleapis.com/**", lambda route: route.abort())
        page.route("**://fonts.gstatic.com/**", lambda route: route.abort())

        for name in ["index.html", "du-an.html", "tong-ket.html"]:
            url = (ROOT / name).as_uri()
            page.goto(url, wait_until="load", timeout=15000)
            page.wait_for_timeout(250)
            shot = SCREENSHOT_DIR / f"web_{name.replace('.html', '')}.png"
            page.screenshot(path=str(shot), full_page=False)
            print("Captured:", shot)

        page.goto((ROOT / "du-an.html").as_uri(), wait_until="load", timeout=15000)
        for anchor in ["b2", "b5", "b6"]:
            page.locator(f"#{anchor}").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            shot = SCREENSHOT_DIR / f"web_duan_{anchor}.png"
            page.screenshot(path=str(shot), full_page=False)
            print("Captured:", shot)

        browser.close()


if __name__ == "__main__":
    main()
