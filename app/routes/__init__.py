from fastapi import FastAPI

from app.routes.auth_route import router as auth_router
from app.routes.customer_route import router as customer_router
from app.routes.district_route import router as district_router
from app.routes.product_category_route import router as product_category_router
from app.routes.product_route import router as product_router
from app.routes.province_route import router as province_router
from app.routes.role_route import router as role_router
from app.routes.supplier_route import router as supplier_router
from app.routes.user_route import router as user_router
from app.routes.unit_route import router as unit_router

def register_routes(app: FastAPI) -> None:
    app.include_router(auth_router)
    app.include_router(customer_router)
    app.include_router(district_router)
    app.include_router(product_category_router)
    app.include_router(province_router)
    app.include_router(role_router)
    app.include_router(supplier_router)
    app.include_router(user_router)
    app.include_router(unit_router)
    app.include_router(product_router)
