"""Writes the textures of the *_textured.glb files beside them, as the build scripts in tools/ read them: <model>_BaseColor.png, _ORM.png, _Normal.png.

    python source_models/unpack_textures.py [folder to write to]
"""
import glob
import json
import os
import struct
import sys

here = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else here
os.makedirs(out, exist_ok=True)
for path in sorted(glob.glob(os.path.join(here, '*_textured.glb'))):
    with open(path, 'rb') as f:
        data = f.read()
    size, = struct.unpack_from('<I', data, 12)              # the JSON part's, after the 12 bytes of the file's header
    gltf = json.loads(data[20:20 + size])
    for image in gltf['images']:
        view = gltf['bufferViews'][image['bufferView']]
        start = 28 + size + view.get('byteOffset', 0)
        with open(os.path.join(out, image['name'] + '.png'), 'wb') as f:
            f.write(data[start:start + view['byteLength']])
        print(image['name'] + '.png')
