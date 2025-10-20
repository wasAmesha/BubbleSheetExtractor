import cv2
import numpy as np
import pytesseract

def load_and_preprocess_image(image_path):
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image at {image_path}")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian Blur
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Adaptive thresholding for more consistent results under variable lighting
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2
    )

    return image, thresh

def get_marked_answers(thresh, num_questions=100, options_per_question=4):
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    bubble_contours = []
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        aspect_ratio = w / float(h)
        area = cv2.contourArea(c)
        if 400 < area < 2000 and 0.8 <= aspect_ratio <= 1.2:
            bubble_contours.append(c)

    bubble_contours = sorted(bubble_contours, key=lambda c: (cv2.boundingRect(c)[1], cv2.boundingRect(c)[0]))

    print(f"🧪 Detected {len(bubble_contours)} potential bubbles")

    answers = {}
    filled_bubbles = []

    for i in range(0, len(bubble_contours), options_per_question):
        question_bubbles = bubble_contours[i:i + options_per_question]
        if len(question_bubbles) != options_per_question:
            continue

        question_bubbles = sorted(question_bubbles, key=lambda c: cv2.boundingRect(c)[0])

        filled = None
        max_pixel = 0
        for idx, c in enumerate(question_bubbles):
            mask = np.zeros(thresh.shape, dtype="uint8")
            cv2.drawContours(mask, [c], -1, 255, -1)
            total = cv2.countNonZero(cv2.bitwise_and(thresh, thresh, mask=mask))

            if total > max_pixel and total > 100:
                max_pixel = total
                filled = idx

        x, y, w, h = cv2.boundingRect(question_bubbles[0])
        roi_x1 = max(x - 60, 0)
        roi = thresh[y:y + h, roi_x1:x]

        config = "--psm 7 -c tessedit_char_whitelist=0123456789"
        roi = cv2.bitwise_not(roi)
        roi = cv2.resize(roi, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        roi = cv2.GaussianBlur(roi, (3, 3), 0)

        text = pytesseract.image_to_string(roi, config=config).strip()

        try:
            question_number = int(text)
        except ValueError:
            print(f"⚠️  OCR failed near ({x},{y}). Text: '{text}'. Skipping.")
            continue

        selected_option = chr(65 + filled) if filled is not None else None
        answers[question_number] = selected_option

        if filled is not None:
            filled_bubbles.append(question_bubbles[filled])

        print(f"OCR Q{x},{y}: '{text}' → Option {selected_option or '-'}")

    color_image = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
    draw_bubbles(color_image, bubble_contours, filled_bubbles)

    return answers

def extract_student_answers(image_path, num_questions=100, options_per_question=4):
    try:
        _, thresh = load_and_preprocess_image(image_path)
        answers = get_marked_answers(thresh, num_questions, options_per_question)
        return [{"question_number": k, "selected_option": v} for k, v in answers.items()]
    except Exception as e:
        print(f"❌ Failed to process {image_path}: {e}")
        return []

def draw_bubbles(image, all_contours, filled_contours, color_all=(0, 255, 0), color_filled=(0, 0, 255)):
    for c in all_contours:
        cv2.drawContours(image, [c], -1, color_all, 1)
    for c in filled_contours:
        cv2.drawContours(image, [c], -1, color_filled, 2)

    window_name = "Detected & Selected Bubbles"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window_name, 1000, 800)

    cv2.imshow(window_name, image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


# import cv2
# import numpy as np
# from transformers import TrOCRProcessor, VisionEncoderDecoderModel
# from PIL import Image
# import torch

# # Initialize TrOCR model and processor once
# processor = TrOCRProcessor.from_pretrained("microsoft/trocr-base-printed")
# model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-base-printed")

# def load_and_preprocess_image(image_path):
#     image = cv2.imread(image_path)
#     if image is None:
#         raise ValueError(f"Could not load image at {image_path}")

#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
#     blurred = cv2.GaussianBlur(gray, (5, 5), 0)

#     thresh = cv2.adaptiveThreshold(
#         blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#         cv2.THRESH_BINARY_INV, 11, 2
#     )

#     return image, thresh


# def extract_text_trocr(roi):
#     """Extract text from ROI using TrOCR model."""
#     # Convert OpenCV image to PIL
#     pil_image = Image.fromarray(roi)

#     # Process the image
#     pixel_values = processor(pil_image, return_tensors="pt").pixel_values

#     # Generate text
#     with torch.no_grad():
#         generated_ids = model.generate(pixel_values)
#         generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

#     return generated_text.strip()


# def get_marked_answers(thresh, num_questions=100, options_per_question=4):
#     contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

#     bubble_contours = []
#     for c in contours:
#         x, y, w, h = cv2.boundingRect(c)
#         aspect_ratio = w / float(h)
#         area = cv2.contourArea(c)
#         if 400 < area < 2000 and 0.8 <= aspect_ratio <= 1.2:
#             bubble_contours.append(c)

#     bubble_contours = sorted(bubble_contours, key=lambda c: (cv2.boundingRect(c)[1], cv2.boundingRect(c)[0]))
#     print(f"🧪 Detected {len(bubble_contours)} potential bubbles")

#     answers = {}
#     filled_bubbles = []

#     for i in range(0, len(bubble_contours), options_per_question):
#         question_bubbles = bubble_contours[i:i + options_per_question]
#         if len(question_bubbles) != options_per_question:
#             continue

#         question_bubbles = sorted(question_bubbles, key=lambda c: cv2.boundingRect(c)[0])

#         filled = None
#         max_pixel = 0
#         for idx, c in enumerate(question_bubbles):
#             mask = np.zeros(thresh.shape, dtype="uint8")
#             cv2.drawContours(mask, [c], -1, 255, -1)
#             total = cv2.countNonZero(cv2.bitwise_and(thresh, thresh, mask=mask))

#             if total > max_pixel and total > 100:
#                 max_pixel = total
#                 filled = idx

#         x, y, w, h = cv2.boundingRect(question_bubbles[0])
#         roi_x1 = max(x - 60, 0)
#         roi = thresh[y:y + h, roi_x1:x]

#         roi = cv2.bitwise_not(roi)
#         roi = cv2.resize(roi, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
#         roi = cv2.GaussianBlur(roi, (3, 3), 0)

#         text = extract_text_trocr(roi)

#         try:
#             question_number = int(text)
#         except ValueError:
#             print(f"⚠️  OCR failed near ({x},{y}). Text: '{text}'. Skipping.")
#             continue

#         selected_option = chr(65 + filled) if filled is not None else None
#         answers[question_number] = selected_option

#         if filled is not None:
#             filled_bubbles.append(question_bubbles[filled])

#         print(f"OCR Q{x},{y}: '{text}' → Option {selected_option or '-'}")

#     color_image = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
#     draw_bubbles(color_image, bubble_contours, filled_bubbles)
#     return answers


# def extract_student_answers(image_path, num_questions=100, options_per_question=4):
#     try:
#         _, thresh = load_and_preprocess_image(image_path)
#         answers = get_marked_answers(thresh, num_questions, options_per_question)
#         return [{"question_number": k, "selected_option": v} for k, v in answers.items()]
#     except Exception as e:
#         print(f"❌ Failed to process {image_path}: {e}")
#         return []


# def draw_bubbles(image, all_contours, filled_contours, color_all=(0, 255, 0), color_filled=(0, 0, 255)):
#     for c in all_contours:
#         cv2.drawContours(image, [c], -1, color_all, 1)
#     for c in filled_contours:
#         cv2.drawContours(image, [c], -1, color_filled, 2)

#     window_name = "Detected & Selected Bubbles"
#     cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
#     cv2.resizeWindow(window_name, 1000, 800)

#     cv2.imshow(window_name, image)
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
