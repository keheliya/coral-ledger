#!/usr/bin/env python3
"""Capture the actual generated demo UI with Playwright Chromium."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--pages',type=Path,default=ROOT/'demo-output');p.add_argument('--output',type=Path,default=ROOT/'docs/screenshots');args=p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch()
 page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,color_scheme='dark')
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for source,name in [('index.html','dashboard'),('planner.html','planner'),('story.html','story')]:
  page.goto((args.pages/source).resolve().as_uri());page.wait_for_load_state('load')
  if source=='planner.html':page.locator('#fishRows tr').first.wait_for()
  page.screenshot(path=str(args.output/(name+'.png')))
 page.locator('#active-guides [data-guide="FreeWaterGiant"]').click()
 page.locator('dialog[open]').wait_for()
 page.screenshot(path=str(args.output/'quest-guide.png'))
 page.keyboard.press('Escape');assert page.locator('dialog[open]').count()==0
 assert not errors,errors
 browser.close()
print('Captured four screenshots of the generated demo; no browser script errors.')
