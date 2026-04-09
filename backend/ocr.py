import easyocr

reader = easyocr.Reader(['en'])

def read_plate(plate_img):
    results = reader.readtext(plate_img)

    if not results:
        return None

    # pick highest confidence result
    best_bbox, text, confidence = max(results, key=lambda x: x[2])  # type: ignore

    if confidence > 0.4:   # threshold  # type: ignore
        return text

    return None