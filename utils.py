def find_exact_match(resource_list, resource_name):
    """Find exact name match in resource list.

    Args:
        resource_list: List of resources with 'name' field
        resource_name: Name to search for

    Returns:
        Index of matching resource, or -1 if not found
    """
    for index in range(len(resource_list)):
        if resource_list[index]["name"] == resource_name:
            return index
    return -1
