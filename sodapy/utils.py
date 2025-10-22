import requests

from .constants import DEFAULT_API_PATH, OLD_API_PATH


# Utility methods
def raise_for_status(response):
    """
    Custom raise_for_status with more appropriate error message.
    """
    http_error_msg = ""

    if 400 <= response.status_code < 500:
        http_error_msg = "{0} Client Error: {1}".format(
            response.status_code, response.reason
        )

    elif 500 <= response.status_code < 600:
        http_error_msg = "{0} Server Error: {1}".format(
            response.status_code, response.reason
        )

    if http_error_msg:
        try:
            more_info = response.json().get("message")
        except ValueError:
            more_info = None
        if more_info and more_info.lower() != response.reason.lower():
            http_error_msg += ".\n\t{0}".format(more_info)
        raise requests.exceptions.HTTPError(http_error_msg, response=response)


def clear_empty_values(args):
    """
    Scrap junk data from a dict.
    """
    result = {}
    for param in args:
        if args[param] is not None:
            result[param] = args[param]
    return result


def format_old_api_request(dataid=None, content_type=None):

    if dataid is not None:
        if content_type is not None:
            return "{0}/{1}.{2}".format(OLD_API_PATH, dataid, content_type)
        else:
            return "{0}/{1}".format(OLD_API_PATH, dataid)
    else:
        if content_type is not None:
            return "{0}.{1}".format(OLD_API_PATH, content_type)
        else:
            raise Exception(
                "This method requires at least a dataset_id or content_type."
            )


def format_new_api_request(dataid=None, row_id=None, content_type=None):
    if dataid is not None:
        if content_type is not None:
            if row_id is not None:
                return "{0}{1}/{2}.{3}".format(
                    DEFAULT_API_PATH, dataid, row_id, content_type
                )
            else:
                return "{0}{1}.{2}".format(DEFAULT_API_PATH, dataid, content_type)

    raise Exception("This method requires at least a dataset_id or content_type.")


def authentication_validation(username, password, access_token):
    """
    Only accept one form of authentication.
    """
    # Count how many authentication methods are provided
    auth_methods = 0
    
    # Check if username/password authentication is provided
    if username is not None and password is not None:
        auth_methods += 1
    elif username is not None or password is not None:
        # If only one of username or password is provided, it's invalid
        raise Exception("Both username and password must be provided together.")
    
    # Check if access token authentication is provided
    if access_token is not None:
        auth_methods += 1
    
    # Ensure exactly one authentication method is provided
    if auth_methods == 0:
        raise Exception("No authentication method provided. Please provide either username/password or access_token.")
    elif auth_methods > 1:
        raise Exception("Multiple authentication methods provided. Please provide either username/password or access_token, not both.")


def download_file(url, local_filename):
    """
    Utility function that downloads a chunked response from the specified url to a local path.
    This method is suitable for larger downloads.
    """
    response = requests.get(url, stream=True)
    with open(local_filename, "wb") as outfile:
        for chunk in response.iter_content(chunk_size=1024):
            if chunk:  # filter out keep-alive new chunks
                outfile.write(chunk)
