import os, subprocess, time, urllib.request, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root))
work=tempfile.TemporaryDirectory()
from playwright.sync_api import sync_playwright
env={**os.environ,"DEMO_SEED":"true","DATABASE_URL":"sqlite:///"+str(Path(work.name)/"demo.db"),"UPLOAD_DIR":str(Path(work.name)/"uploads")}
p=subprocess.Popen([sys.executable,"-m","uvicorn","backend.main:app","--host","127.0.0.1","--port","8765"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
    for i in range(60):
        try: urllib.request.urlopen("http://127.0.0.1:8765/health");break
        except Exception: time.sleep(.3)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"),args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--single-process"])
        page=browser.new_page(viewport={"width":1280,"height":800})
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        base="http://127.0.0.1:8765"
        for k in ["lost","housing","events","jobs","materials","academic","market","community"]:
            page.goto(base+"/campus/"+k)
            page.locator(".campus-listing").first.wait_for(timeout=10000)
            assert page.locator(".campus-listing").count()==4,k
            page.locator(".campus-listing").first.click()
            page.locator(".listing-details").wait_for()
            print("PASS",k,flush=True)
        page.goto(base+"/student/login")
        page.get_by_label("Username").fill("demo_student")
        page.get_by_label("Password",exact=True).fill("DemoStudent123!")
        page.get_by_role("button",name="Sign in",exact=True).click()
        page.get_by_role("heading",name="My campus account").wait_for()
        page.goto(base+"/campus/new/lost")
        page.locator("form select").first.select_option(index=1)
        page.get_by_label("Title",exact=True).fill("Browser test lost item")
        page.get_by_label("Description",exact=True).fill("I lost an item near the library entrance.")
        page.get_by_label("Item category").fill("Other")
        page.get_by_label("Location",exact=True).fill("Library")
        page.get_by_label("Lost/found date").fill("2026-12-07")
        page.locator("input[type=file]").set_input_files({"name":"sample.png","mimeType":"image/png","buffer":__import__("backend.campus_seed",fromlist=["demo_png"]).demo_png((50,70,120))})
        page.get_by_text("Remove",exact=True).wait_for()
        page.get_by_role("button",name="Save submission").click()
        page.get_by_text("Browser test lost item",exact=True).wait_for()
        print("PASS student upload and submission",flush=True)
        page.set_viewport_size({"width":375,"height":812})
        page.goto(base+"/campus/housing")
        page.locator(".campus-listing").first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),"mobile overflow"
        assert not errors,errors
        print("PASS mobile width and no JS errors",flush=True)
        browser.close()
finally:
    p.terminate();p.wait();work.cleanup()
