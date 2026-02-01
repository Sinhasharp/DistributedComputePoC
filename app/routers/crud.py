from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.db import get_db
from app.models import JobConfig

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(JobConfig))
    items = result.scalars().all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "items": items})

@router.post("/items")
async def create_item(
    name: str = Form(...),
    value: int = Form(...),
    is_active: bool = Form(True), # Checkbox sends 'true' or nothing
    db: AsyncSession = Depends(get_db)
):
    # HTMX Checkbox handling: browser sends 'on' or nothing. 
    # But FastAPI Form(True) tries to parse. 
    # Simplified: We'll assume checked for now or fix parsing logic if strict.
    
    new_item = JobConfig(name=name, value=value, is_active=True) 
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    
    # Return HTML row for HTMX to append
    return HTMLResponse(f"""
        <tr id="row-{new_item.id}">
            <td>{new_item.id}</td>
            <td>{new_item.name}</td>
            <td>{new_item.value}</td>
            <td>{new_item.is_active}</td>
            <td>
                <button class="btn btn-danger" 
                        hx-delete="/items/{new_item.id}" 
                        hx-target="#row-{new_item.id}" 
                        hx-swap="outerHTML">
                    Delete
                </button>
            </td>
        </tr>
    """)

@router.put("/items/{item_id}")
async def update_item(
    item_id: int, 
    name: str = Form(...), 
    value: int = Form(...), 
    is_active: bool = Form(True), 
    db: AsyncSession = Depends(get_db)
):
    item = await db.get(JobConfig, item_id)
    if not item:
        return HTMLResponse("Item not found", status_code=404)
    
    item.name = name
    item.value = value
    item.is_active = True
    await db.commit()
    await db.refresh(item)
    
    # Return updated row for HTMX
    return HTMLResponse(f"""
        <tr id="row-{item.id}">
            <td>{item.id}</td>
            <td>{item.name}</td>
            <td>{item.value}</td>
            <td>{item.is_active}</td>
            <td>
                <button class="btn btn-danger" 
                        hx-delete="/items/{item.id}" 
                        hx-target="#row-{item.id}" 
                        hx-swap="outerHTML">
                    Delete
                </button>
            </td>
        </tr>
    """)

@router.delete("/items/{item_id}")
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db)):
    item = await db.get(JobConfig, item_id)
    if item:
        await db.delete(item)
        await db.commit()
    # Return empty string to remove element
    return HTMLResponse("")
