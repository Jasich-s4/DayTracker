[app]

title = DayTracker
package.name = daytracker
package.domain = org.daytracker

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 0.1

requirements = python3,kivy

icon.filename = %(source.dir)s/icon.png

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 27.3.13750724
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a

p4a.fork = kivy
p4a.branch = master
p4a.bootstrap = sdl2

[buildozer]

log_level = 2
warn_on_root = 1
