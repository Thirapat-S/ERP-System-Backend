from fastapi import HTTPException

def raise_error(status_code: int, message: str, error_detail: str = None):
    raise HTTPException(
        status_code=status_code,
        detail={
            "message": message,
            "error_detail": error_detail
        }
    )