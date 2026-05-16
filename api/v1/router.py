from fastapi import APIRouter
from api.v1.endpoints import user, auth, commodity, category, cart, order, evaluate, merchant, admin, upload, address

api_router = APIRouter()
api_router.include_router(user.router)
api_router.include_router(auth.router)
api_router.include_router(commodity.router)
api_router.include_router(category.router)
api_router.include_router(cart.router)
api_router.include_router(order.router)
api_router.include_router(evaluate.router)
api_router.include_router(merchant.router)
api_router.include_router(admin.router)
api_router.include_router(upload.router)
api_router.include_router(address.router)
