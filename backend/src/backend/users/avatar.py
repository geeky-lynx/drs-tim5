from io import BytesIO
from PIL import Image, UnidentifiedImageError
from backend.errors import ApiError
from backend.extensions import db

def save_avatar(user, file):
    #check if the user sent a file
    if file is None or file.filename == "":
        raise ApiError(400, "missing_file", "Izaberi sliku!")

    #read up to 2MB plus one byte to check the size
    data = file.read(2 * 1024 * 1024 + 1)
    if len(data) > 2 * 1024 * 1024:
        raise ApiError(422, "file_too_large", "Slika moze imati do 2MB!")

    try:
        #opening the image to check for its format and dimensions
        image = Image.open(BytesIO(data))

        if image.format not in ["JPEG", "PNG"]:
            raise ApiError(422, "invalid_size", "Slika moze biti u formatu JPEG ili PNG")

        if image.width > 1024 or image.height > 1024:
            raise ApiError(422, "invalid_size", "Slika moze imati do 1024x1024")

        #convert to PNG and remove original image metadata
        clean_image = image.convert("RGBA")
        clean_image.info.clear()

        output = BytesIO()
        clean_image.save(output, format = "PNG")
    except(UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ApiError(422, "invalid_image", "Fajl nije ispravan!")

    #save the image inside the database
    user.avatar = output.getvalue()
    user.avatar_mime = "image/png"
    db.session.commit()