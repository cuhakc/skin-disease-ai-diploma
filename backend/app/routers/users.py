"""FR-10 (profile) and FR-11 (account deletion)."""

from fastapi import APIRouter, Request, Response, status

from ..deps import DbDep, UserDep
from ..models import User
from ..schemas import Error, UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut, responses={401: {"model": Error}})
def me(user: UserDep) -> User:
    return user


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT, responses={401: {"model": Error}})
def delete_me(user: UserDep, db: DbDep, request: Request) -> Response:
    storage = request.app.state.storage
    image_names = [d.image_path for d in user.diagnoses]
    db.delete(user)  # consents and diagnosis records cascade
    db.commit()
    for name in image_names:  # files are removed after the DB commit succeeds
        storage.delete(name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
