import os
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

files = os.listdir('media/products')
keep = [f for f in files if not f.startswith(('gen', 'nike_', 'wc_', 'mc_', 'ms_', 'ws_', 'w_set_', 'mens_set', 'womens_set', 'Phantom', 'Giày', 'media__'))]

print("USER ADDED FILES:")
for f in keep:
    print(f)
