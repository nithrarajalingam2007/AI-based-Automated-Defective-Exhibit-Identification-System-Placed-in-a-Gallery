import cv2
import numpy as np

def detect_defect(image_path):
    img = cv2.imread(image_path)

    if img is None:
        return "Image not found"

    # Resize image for stable processing
    img = cv2.resize(img, (500, 500))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # -----------------------------
    # 1) Blur detection
    # -----------------------------
    lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    if lap_var < 80:
        return "Blurred Exhibit Image"

    # -----------------------------
    # 2) Brightness detection
    # -----------------------------
    brightness = np.mean(gray)
    if brightness < 40:
        return "Very Dark Exhibit Image"
    elif brightness > 220:
        return "Overexposed / Very Bright Exhibit Image"

    # -----------------------------
    # 3) Noise detection
    # -----------------------------
    blur_for_noise = cv2.GaussianBlur(gray, (5, 5), 0)
    noise = np.mean(cv2.absdiff(gray, blur_for_noise))
    if noise > 25:
        return "Noisy / Distorted Exhibit Image"

    # -----------------------------
    # 4) Crack / edge line detection
    # -----------------------------
    edges = cv2.Canny(gray, 50, 150)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=60,
                            minLineLength=40, maxLineGap=5)

    crack_detected = False
    if lines is not None:
        for line in lines:
            x1, y1, x2, y2 = line[0]
            length = np.sqrt((x2 - x1)*2 + (y2 - y1)*2)
            if length > 80:
                crack_detected = True
                break

    # -----------------------------
    # 5) Missing part / broken region detection
    # -----------------------------
    _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    missing_detected = False
    dark_spot_detected = False
    edge_damage_detected = False

    h_img, w_img = gray.shape

    for cnt in contours:
        area = cv2.contourArea(cnt)

        if area < 100:
            continue

        x, y, w, h = cv2.boundingRect(cnt)

        # Missing / broken large region
        if area > 7000:
            missing_detected = True

        # Dark stain / dark patch
        if 500 < area < 5000:
            dark_spot_detected = True

        # Edge damage near border of image
        if (x < 20 or y < 20 or x + w > w_img - 20 or y + h > h_img - 20) and area > 1000:
            edge_damage_detected = True

    # -----------------------------
    # 6) Surface scratch / thin defect detection
    # -----------------------------
    scratch_detected = False
    if lines is not None:
        thin_line_count = 0
        for line in lines:
            x1, y1, x2, y2 = line[0]
            length = np.sqrt((x2 - x1)*2 + (y2 - y1)*2)
            if 20 < length < 80:
                thin_line_count += 1
        if thin_line_count > 8:
            scratch_detected = True

    # -----------------------------
    # 7) Edge density for heavy damage
    # -----------------------------
    edge_pixels = cv2.countNonZero(edges)
    if edge_pixels > 25000:
        return "Heavily Damaged Exhibit"

    # -----------------------------
    # 8) Tilt / rotation check (simple)
    # -----------------------------
    coords = np.column_stack(np.where(edges > 0))
    if len(coords) > 50:
        rect = cv2.minAreaRect(coords)
        angle = rect[-1]

        if angle < -20 or angle > 20:
            return "Tilted / Misaligned Exhibit"

    # -----------------------------
    # Final decision order
    # -----------------------------
    if missing_detected:
        return "Missing Part Detected"
    elif crack_detected:
        return "Crack Detected"
    elif scratch_detected:
        return "Scratch Detected"
    elif edge_damage_detected:
        return "Edge Damage Detected"
    elif dark_spot_detected:
        return "Dark Stain / Spot Detected"
    else:
        return "Normal Exhibit"