import torch
import clip
from PIL import Image
import cv2
import numpy as np

class ClipService:
    def __init__(self, model_name="ViT-B/32"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load(model_name, device=self.device)
    def _detect_dominant_color(self, image_path):
        img = cv2.imread(image_path)
        if img is None:
            return "Unknown"
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, _ = img.shape
        margin = int(min(h, w) * 0.1)
        img = img[margin:h - margin, margin:w - margin]
        img = cv2.resize(img, (120, 120))
        pixels = img.reshape((-1, 3))
        pixels = np.float32(pixels)
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.2)
        _, labels, centers = cv2.kmeans(pixels, 3, None, criteria, 5, cv2.KMEANS_RANDOM_CENTERS)
        centers = np.uint8(centers)
        counts = np.bincount(labels.flatten())
        dom_color = centers[np.argmax(counts)]
        r, g, b = dom_color
        hsv = cv2.cvtColor(np.uint8([[dom_color]]), cv2.COLOR_RGB2HSV)[0][0]
        h, s, v = hsv

        # --- Step 1: Handle near-black and dark navy properly ---
        if v < 60:
            # If it’s dark but slightly bluish, treat it as “Black” instead of Blue
            if 90 < h <= 140:
                return "Black"
            return "Black"
        if v < 100 and s < 60:
            return "Dark Gray"

        # --- Step 2: Light/neutral tones ---
        if s < 40 and v > 200:
            if 85 < h <= 140:
                return "Light Blue"
            return "White"
        if s < 40 and 120 < v < 200:
            return "Gray"

        # --- Step 3: Warm tones ---
        if 5 <= h <= 20:
            if v < 100:
                return "Dark Brown"
            elif 100 <= v < 160:
                return "Brown"
            elif 160 <= v < 200:
                return "Tan"
            else:
                return "Beige"
        if 20 < h <= 35:
            if v < 160:
                return "Tan"
            elif 160 <= v < 200:
                return "Khaki"
            else:
                return "Light Khaki"

        # --- Step 4: Greens ---
        if 35 < h <= 55:
            if s < 80 and v > 150:
                return "Olive Green"
            return "Sage Green"
        if 55 < h <= 85:
            return "Green"

        # --- Step 5: Blues and Purples ---
        if 85 < h <= 140:
            if v < 100:
                return "Dark Blue"
            if v > 180:
                return "Light Blue"
            return "Blue"
        if 140 < h <= 160:
            return "Purple"
        if 160 < h < 170:
            return "Pink"

        # --- Step 6: Reds ---
        if h >= 170 or h <= 5:
            return "Red"

        return "Unknown"


    def classify(self, image_path, candidates=None):
        """
        Classify clothing item with CLIP (accurate top & bottom recognition)
        Returns a label like 'Blue Formal Shirt' or 'Brown Jeans'
        """
        try:
            image = self.preprocess(Image.open(image_path)).unsqueeze(0).to(self.device)
        except Exception as e:
            raise RuntimeError(f"Image load failed: {e}")

        if not candidates:
            candidates = [
    # --- T-shirts ---
    "sleeveless t-shirt",
    "plain t-shirt with short sleeves",
    "long sleeve t-shirt",
    # --- Shirts ---
    "formal shirt with buttons and collar",
    "casual shirt with buttons",
    "polo shirt with short sleeves and collar",
    "kurta traditional long shirt",
    # --- Outerwear ---
    "hoodie with hood and long sleeves",
    "sweatshirt with long sleeves",
    "blazer or suit jacket",
    "denim jacket",
    # --- Bottom wear ---
    "denim jeans pants",
    "formal trousers with crease",
    "chinos slim fit pants",
    "casual cotton pants",
    "joggers or track pants",
    "shorts or half pants",
    "cargo pants with pockets",
    "sweatpants or gym pants",
    "skirt knee-length",
    "long skirt or maxi skirt"
]   


        prompts = [f"a clear studio photo of a person wearing {c}" for c in candidates]
        text = clip.tokenize(prompts).to(self.device)

        with torch.no_grad():
            image_features = self.model.encode_image(image)
            text_features = self.model.encode_text(text)
            image_features /= image_features.norm(dim=-1, keepdim=True)
            text_features /= text_features.norm(dim=-1, keepdim=True)
            similarity = (100.0 * image_features @ text_features.T).softmax(dim=-1)

        best_idx = similarity[0].argmax().item()
        clothing_type = candidates[best_idx]
        color = self._detect_dominant_color(image_path)

        # Clean formatting: Proper Title Case
        color = color.strip().title()
        item = clothing_type.strip().replace("a photo of", "").strip().title()

        label = f"{color} {item}".strip()
        return label