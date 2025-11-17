
import re

# --- Good Deal Detection Module ---

def is_good_deal(item, estimated_market_price, extracted_product_info, vinted_shipping_cost=0.0, vinted_buyer_protection_fee=0.0, size=None, color=None, material=None, style=None):
    """Determines if a Vinted item is considered a 'good deal'."""
    # Extract numeric Vinted price
    vinted_item_price_numeric = 0.0
    try:
        price_match = re.search(r'(\d+[.,]\d{1,2}|\d+)', str(item.price))
        if price_match:
            vinted_item_price_str = price_match.group(1).replace(',', '.')
            vinted_item_price_numeric = float(vinted_item_price_str)
    except ValueError:
        pass # vinted_item_price_numeric remains 0.0

    total_vinted_cost = vinted_item_price_numeric + vinted_shipping_cost + vinted_buyer_protection_fee

    # Handle cases where estimated_market_price is None or zero
    if estimated_market_price is None or estimated_market_price <= 0:
        return False

    # If Vinted price is higher or equal, it's not a good deal
    if total_vinted_cost >= estimated_market_price:
        return False

    # Calculate the percentage saving
    price_difference = estimated_market_price - total_vinted_cost
    percentage_saving = (price_difference / estimated_market_price) * 100

    # Define base discount threshold (e.g., at least 20% cheaper than market price)
    base_discount_threshold = 20 # percentage

    # Incorporate item's quality (condition) to adjust the threshold
    # Assuming item.status holds the condition. Possible values: 'new_with_tags', 'new_without_tags', 'very_good', 'good', 'satisfactory'
    condition = item.status if hasattr(item, 'status') else 'unknown'

    quality_adjustment = {
        'new_with_tags': 0,        # No additional discount needed for top condition
        'new_without_tags': 0,     # Small adjustment for very good condition
        'very_good': -5,           # Might accept slightly less discount for very good condition
        'good': -10,               # Requires more discount for 'good' condition
        'satisfactory': -20,       # Requires significantly more discount for 'satisfactory' condition
        'unknown': -10             # Default for unknown condition
    }

    adjusted_discount_threshold = base_discount_threshold + quality_adjustment.get(condition, 0)
    # Further adjust threshold based on extracted product info
    if size == 'XS' or size == 'XXS' or size == '34':
        adjusted_discount_threshold += 5 # Smaller sizes might be harder to sell, so a smaller discount might still be a good deal
    elif size == 'XL' or size == 'XXL' or size == '44' or size == '46':
        adjusted_discount_threshold += 5 # Larger sizes can also be harder to sell

    if color in ['black', 'noir', 'white', 'blanc']:
        adjusted_discount_threshold -= 2 # Very popular colors might not need as deep a discount
    elif color in ['red', 'rouge', 'orange', 'jaune']:
        adjusted_discount_threshold += 3 # Less common colors might require higher discounts

    if material in ['silk', 'soie', 'cashmere', 'cachemire', 'leather', 'cuir']:
        adjusted_discount_threshold -= 5 # Premium materials hold value better
    elif material in ['polyester', 'viscose']:
        adjusted_discount_threshold += 2 # Common synthetic materials might need more discount

    if style == 'vintage':
        adjusted_discount_threshold -= 5 # Vintage items can have unique value
    elif style == 'fast-fashion': # Assuming this can be inferred or passed
        adjusted_discount_threshold += 5 # Fast-fashion items depreciate quickly

    # Further adjust threshold based on extracted product info
    if size == 'XS' or size == 'XXS':
        adjusted_discount_threshold += 5 # Smaller sizes might be harder to sell, so a smaller discount might still be a good deal
    elif size == 'XL' or size == 'XXL':
        adjusted_discount_threshold += 5 # Larger sizes can also be harder to sell

    if color in ['black', 'noir', 'white', 'blanc']:
        adjusted_discount_threshold -= 2 # Very popular colors might not need as deep a discount
    elif color in ['red', 'rouge', 'orange', 'jaune']:
        adjusted_discount_threshold += 3 # Less common colors might require higher discounts

    if material in ['silk', 'soie', 'cashmere', 'cachemire', 'leather', 'cuir']:
        adjusted_discount_threshold -= 5 # Premium materials hold value better
    elif material in ['polyester', 'viscose']:
        adjusted_discount_threshold += 2 # Common synthetic materials might need more discount

    if style == 'vintage':
        adjusted_discount_threshold -= 5 # Vintage items can have unique value
    elif style == 'fast-fashion': # Assuming this can be inferred or passed
        adjusted_discount_threshold += 5 # Fast-fashion items depreciate quickly


    # Check if it meets the adjusted discount threshold
    if percentage_saving >= adjusted_discount_threshold:
        return True
    else:
        return False
