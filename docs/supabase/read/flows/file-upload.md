# A picture is uploaded and shown small

Who decides about a file, and where do the bytes go?

1. **The user uploads a picture** (app > api-gw, `POST /storage/v1/object/{bucket}/{path}, GET /storage/v1/object/public/{bucket}/{path}`) 
2. **No key check at the door** (api-gw > storage, `POST /object/{bucket}/{path}, GET /render/image/{bucket}/{path}`) The gateway passes everything under /storage/v1 on. Storage checks the JWT.
3. **May this user write here?** (storage > db, `storage.objects, storage.buckets`) Storage tries the insert as the user and rolls it back. If a policy says no, the upload stops here.
4. **The bytes go to the folder** (storage > file-volume, `write and read {bucket}/{path}/{version}`) Then the real row is written to storage.objects.
5. **Another page wants it 200 pixels wide** (app > api-gw, `GET /storage/v1/render/image/public/{bucket}/{path}`) 
6. **Storage looks up the file** (api-gw > storage, `POST /object/{bucket}/{path}, GET /render/image/{bucket}/{path}`) 
7. **Storage asks for a small copy** (storage > imgproxy, `GET /public/{size}/plain/{file}`) It sends the path of the file and the size, not the picture.
8. **imgproxy opens the file itself** (file-volume > imgproxy, `local:///var/lib/storage/…`) Both containers mount the same folder. The small picture goes back the same way.
