"""Finished sounds are kept, because a sound file is a little different each time it is made. python make_all.py --sounds makes all of them again."""
import os,shutil,sys
AGAIN='--sounds' in sys.argv
def kept(name,to):
    """name is like train/horn.ogg"""
    p='../pack/assets/stalin/sounds/'+name
    if AGAIN or not os.path.isfile(p): return False
    shutil.copyfile(p,to); return True
