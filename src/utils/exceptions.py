from fastapi import HTTPException, status


class FileValidationError(HTTPException):
    """Raised when file validation fails"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class DocumentProcessingError(HTTPException):
    """Raised when document processing fails"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document processing failed: {detail}"
        )


class InvoiceProcessingError(HTTPException):
    """Raised when invoice processing fails"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Invoice processing failed: {detail}"
        )


class ConfigurationError(HTTPException):
    """Raised when configuration is missing or invalid"""
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Configuration error: {detail}"
        )
