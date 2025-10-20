# import os
# import cv2
# from image_utils import extract_student_answers
# from save_data import insert_answers

# IMAGE_FOLDER = "images"

# # for filename in os.listdir(IMAGE_FOLDER):
# #     if filename.lower().endswith((".png", ".jpg", ".jpeg")):
# #         image_path = os.path.join(IMAGE_FOLDER, filename)
# #         print(f"Processing: {filename}")
        
# #         image = cv2.imread(image_path)
        
# #         student_id = os.path.splitext(filename)[0]  # Get student_id from filename
# #         answers = extract_student_answers(image_path)
        
# #         if answers:
# #             insert_answers(student_id, answers)
# #             print(f"✅ Saved answers for {student_id}")
# #         else:
# #             print(f"⚠️  No answers detected for {student_id}")


# for filename in os.listdir(IMAGE_FOLDER):
#     if filename.lower().endswith((".png", ".jpg", ".jpeg")):
#         image_path = os.path.join(IMAGE_FOLDER, filename)
#         print(f"Processing: {filename}")
        
#         image = cv2.imread(image_path)
        
#         # Extract exam_id and student_id from filename
#         name_part = os.path.splitext(filename)[0]  # Remove extension
#         parts = name_part.split("_")
        
#         if len(parts) == 2:
#             exam_id, student_id = parts
#         else:
#             print(f"❌ Invalid filename format for: {filename}")
#             continue
        
#         answers = extract_student_answers(image_path)
        
#         # if answers:
#         #     insert_answers(exam_id, student_id, answers)
#         #     print(f"✅ Saved answers for {student_id} (Exam: {exam_id})")
#         # else:
#         #     print(f"⚠️  No answers detected for {student_id} (Exam: {exam_id})")

#         if answers:
#             for a in answers:
#                 print(f"Inserting: exam_id={exam_id}, student_id={student_id}, Q{a['question_number']} → {a['selected_option']}")
#             insert_answers(exam_id, student_id, answers)
#             print(f"✅ Saved answers for {student_id}")
#         else:
#             print(f"⚠️  No answers detected for {student_id}")

import os
import cv2
from image_utils import extract_student_answers
from save_data import insert_answers

IMAGE_FOLDER = "images"

for filename in os.listdir(IMAGE_FOLDER):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        image_path = os.path.join(IMAGE_FOLDER, filename)
        print(f"\n📄 Processing: {filename}")

        name_part = os.path.splitext(filename)[0]
        parts = name_part.split("_")

        if len(parts) != 2:
            print(f"❌ Invalid filename format: {filename} (Expected 'examId_studentId.ext')")
            continue

        exam_id, student_id = parts

        answers = extract_student_answers(image_path)

        if answers:
            for a in answers:
                print(f"📥 Inserting: ExamID={exam_id}, StudentID={student_id}, Q{a['question_number']} → {a['selected_option']}")
            insert_answers(exam_id, student_id, answers)
            print(f"✅ Saved answers for {student_id} (Exam: {exam_id})")
        else:
            print(f"⚠️  No valid answers detected for {student_id} (Exam: {exam_id})")
