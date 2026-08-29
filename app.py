from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from PIL import Image
import io

app = Flask(__name__)
CORS(app)  # Mobile aur Frontend integration ke liye

@app.route('/compress-target', methods=['POST'])
def compress_to_target_kb():
    if 'image' not in request.files or 'target_kb' not in request.form:
        return jsonify({'error': 'Image file aur Target KB zaruri hai!'}), 400

    file = request.files['image']
    target_kb = float(request.form['target_kb'])

    img = Image.open(file.stream)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Binary Search Algorithm - Exact Size Target Match Ke Liye
    low = 1
    high = 95
    best_output = None
    best_size = 0

    while low <= high:
        mid = (low + high) // 2
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=mid, optimize=True)
        size_kb = len(output.getvalue()) / 1024

        if size_kb <= target_kb:
            best_output = output.getvalue()
            best_size = round(size_kb, 2)
            low = mid + 1  # Clarity maximum rakhne ki koshish
        else:
            high = mid - 1 # File size target se badi hai, quality thodi down karo

    if not best_output:
        # Agar lowest quality par bhi target KB se chota nahi hua
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=5, optimize=True)
        best_output = output.getvalue()
        best_size = round(len(best_output) / 1024, 2)

    return send_file(
        io.BytesIO(best_output),
        mimetype='image/jpeg',
        as_attachment=True,
        download_name=f"compressed_{int(best_size)}kb.jpg"
    )

if __name__ == '__main__':
    print("Backend server starting at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
