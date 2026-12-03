from app.schemas import products

def preprocess_product_input(validated_input: products.ProductCreate) -> str:
    """
    Cleans up the validated ProductCreate model, which will be used as input for the
    embedding model. 

    Args:
        validated_input: a pydantic model, which validated the dictionary input
    Returns:
        str: a string which will be used as input for the embedding model
    """
    product_description=""
    for field, value in validated_input:
        if field == "attributes":
            attribute_description = ""
            for key, value_att in value.items():
                attribute_description += f"\t{key}: {value_att}\n"
            product_description += f"attributes:\n{attribute_description}"
        if field != "attributes":
            product_description += f"{field}: {value}\n"

    return product_description