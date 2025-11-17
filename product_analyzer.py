import re
import os
import importlib

# Import DatabaseManager to pass to repositories
import database_manager
importlib.reload(database_manager)
from database_manager import DatabaseManager

# Import the new ProductAttributeRepository
import product_attribute_repository
importlib.reload(product_attribute_repository)
from product_attribute_repository import ProductAttributeRepository

# Instantiate DatabaseManager and ProductAttributeRepository
db_manager = DatabaseManager() # Assuming this connects to the actual database
product_attribute_repo = ProductAttributeRepository(db_manager)

# --- Product Analysis and Normalization Module ---

def extract_and_normalize_product_info(item):
    """Extracts and normalizes brand, model, and other relevant product information from a Vinted item."""
    # Combine title and description for analysis, convert to lowercase
    text_to_analyze = (getattr(item, 'title', '') + " " + getattr(item, 'description', '')).lower()

    extracted_brand = None
    # Get brands from DB, convert to set for faster lookup
    common_brands = set(product_attribute_repo.get_product_attributes_by_type('brand'))
    for brand_from_db in common_brands:
        if brand_from_db in text_to_analyze:
            extracted_brand = brand_from_db.capitalize()
            break

    extracted_model = None
    # Fetch model keywords from DB
    common_model_keywords_list = product_attribute_repo.get_product_attributes_by_type('model_keyword')
    for model_keyword in common_model_keywords_list:
        if model_keyword in text_to_analyze:
            extracted_model = model_keyword.capitalize()
            break

    extracted_size = None
    # Common size patterns (e.g., S, M, L, XL, numerical sizes like 36, 38, 40, US sizes)
    size_pattern = r'\b(xxs|xs|s|m|l|xl|xxl|eu\s*\d{2}|us\s*\d{1,2}|uk\s*\d{1,2}|\d{2,3}(cm)?)\b'
    size_match = re.search(size_pattern, text_to_analyze)
    if size_match:
        extracted_size = size_match.group(1).upper().replace('EU ', '').replace('US ', '').replace('UK ', '')

    extracted_color = None
    common_colors = set(product_attribute_repo.get_product_attributes_by_type('color'))
    for color_from_db in common_colors:
        if color_from_db in text_to_analyze:
            extracted_color = color_from_db.capitalize()
            break

    extracted_material = None
    common_materials = set(product_attribute_repo.get_product_attributes_by_type('material'))
    for material_from_db in common_materials:
        if material_from_db in text_to_analyze:
            extracted_material = material_from_db.capitalize()
            break

    extracted_style = None
    common_styles = set(product_attribute_repo.get_product_attributes_by_type('style'))
    for style_from_db in common_styles:
        if style_from_db in text_to_analyze:
            extracted_style = style_from_db.capitalize()
            break

    return {"brand": extracted_brand, "model": extracted_model, "size": extracted_size, "color": extracted_color, "material": extracted_material, "style": extracted_style}

print("product_analyzer.py has been updated to use ProductAttributeRepository.")
