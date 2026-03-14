import json
import os
from typing import Annotated

from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import SQLModel, create_engine, Session, select

from models import Ordinateur, Employee, Partition, EmployeeOrdi
from forms import EmployeeForm


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

if os.getenv('POSTGRES_USER'):
    pg_url = (
        f"postgresql+psycopg://"
        f"{os.getenv('POSTGRES_USER')}:"
        f"{os.getenv('POSTGRES_PASSWORD')}"
        f"@db:5432/"
        f"{os.getenv('POSTGRES_DB')}"
    )
    print(f"Connexion PostgreSQL: {pg_url}")
    engine = create_engine(pg_url)
else:
    sqlite_url = "sqlite:///database.db"
    connect_args = {"check_same_thread": False}
    print(f"Connexion SQLite: {sqlite_url}")
    engine = create_engine(sqlite_url, connect_args=connect_args)

SQLModel.metadata.create_all(engine)


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    with Session(engine) as session:
        ordi_count = len(session.exec(select(Ordinateur)).all())
        employee_count = len(session.exec(select(Employee)).all())
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"ordi_count": ordi_count, "employee_count": employee_count}
    )


@app.get("/ordis", response_class=HTMLResponse)
async def list_ordis(request: Request):
    with Session(engine) as session:
        all_ordis = session.exec(select(Ordinateur)).all()
        return templates.TemplateResponse(
            request=request,
            name="ordis_list.html",
            context={"ordis": all_ordis}
        )


@app.get("/ordi/{ordi_id}", response_class=HTMLResponse)
async def get_ordi_info(request: Request, ordi_id: int):
    with Session(engine) as session:
        ordi = session.exec(select(Ordinateur).where(Ordinateur.id == ordi_id)).first()
        return templates.TemplateResponse(
            request=request,
            name="ordi.html",
            context={"ordi": ordi}
        )


@app.get("/ordi/{ordi_id}/delete")
async def delete_ordi(ordi_id: int):
    with Session(engine) as session:
        ordi = session.exec(select(Ordinateur).where(Ordinateur.id == ordi_id)).first()
        if ordi is None:
            raise HTTPException(status_code=404, detail="Ordinateur non trouvé")
        session.delete(ordi)
        session.commit()
    return RedirectResponse(url="/ordis", status_code=303)


@app.get("/employees", response_class=HTMLResponse)
async def list_employees(request: Request):
    with Session(engine) as session:
        all_employees = session.exec(select(Employee)).all()
        return templates.TemplateResponse(
            request=request,
            name="employees_list.html",
            context={"employees": all_employees}
        )


@app.get("/employee/create")
async def get_employee_form(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="employee_form.html",
        context={"success": True}
    )


@app.post("/employee/create", response_class=RedirectResponse)
async def submit_employee_form(data: Annotated[EmployeeForm, Form()]):
    with Session(engine) as session:
        employee = Employee(
            first_name=data.first_name,
            family_name=data.family_name
        )
        session.add(employee)
        session.commit()
    return RedirectResponse(url="/employees", status_code=303)


@app.get("/employee/{employee_id}/edit", response_class=HTMLResponse)
async def edit_employee_form(request: Request, employee_id: int):
    with Session(engine) as session:
        employee = session.exec(select(Employee).where(Employee.id == employee_id)).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        return templates.TemplateResponse(
            request=request,
            name="employee_edit.html",
            context={"employee": employee}
        )


@app.post("/employee/{employee_id}/edit")
async def edit_employee_submit(
    employee_id: int,
    first_name: Annotated[str, Form()],
    family_name: Annotated[str, Form()]
):
    with Session(engine) as session:
        employee = session.exec(select(Employee).where(Employee.id == employee_id)).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        employee.first_name = first_name
        employee.family_name = family_name
        session.add(employee)
        session.commit()
    return RedirectResponse(url="/employees", status_code=303)


@app.get("/employee/{employee_id}/delete")
async def delete_employee(employee_id: int):
    with Session(engine) as session:
        employee = session.exec(select(Employee).where(Employee.id == employee_id)).first()
        if employee is None:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        session.delete(employee)
        session.commit()
    return RedirectResponse(url="/employees", status_code=303)


@app.get("/employee/{employee_id}/manage", response_class=HTMLResponse)
async def manage_employee_ordis(request: Request, employee_id: int):
    with Session(engine) as session:
        employee = session.exec(select(Employee).where(Employee.id == employee_id)).first()
        if not employee:
            raise HTTPException(status_code=404, detail="Employé non trouvé")
        all_ordis = session.exec(select(Ordinateur)).all()
        assigned_ordi_ids = [
            link.ordi_id for link in session.exec(
                select(EmployeeOrdi).where(EmployeeOrdi.employee_id == employee_id)
            ).all()
        ]
        return templates.TemplateResponse(
            request=request,
            name="assign_ordi.html",
            context={
                "employee": employee,
                "all_ordis": all_ordis,
                "assigned_ordi_ids": assigned_ordi_ids
            }
        )


@app.post("/employee/{employee_id}/assign/{ordi_id}")
async def assign_ordi_to_employee(employee_id: int, ordi_id: int):
    with Session(engine) as session:
        employee = session.exec(select(Employee).where(Employee.id == employee_id)).first()
        ordi = session.exec(select(Ordinateur).where(Ordinateur.id == ordi_id)).first()
        if not employee or not ordi:
            raise HTTPException(status_code=404, detail="Employé ou ordinateur non trouvé")
        existing = session.exec(
            select(EmployeeOrdi).where(
                EmployeeOrdi.employee_id == employee_id,
                EmployeeOrdi.ordi_id == ordi_id
            )
        ).first()
        if not existing:
            session.add(EmployeeOrdi(employee_id=employee_id, ordi_id=ordi_id))
            session.commit()
    return RedirectResponse(url=f"/employee/{employee_id}/manage", status_code=303)


@app.get("/employee/{employee_id}/remove/{ordi_id}")
async def remove_ordi_from_employee(employee_id: int, ordi_id: int):
    with Session(engine) as session:
        link = session.exec(
            select(EmployeeOrdi).where(
                EmployeeOrdi.employee_id == employee_id,
                EmployeeOrdi.ordi_id == ordi_id
            )
        ).first()
        if link:
            session.delete(link)
            session.commit()
    return RedirectResponse(url=f"/employee/{employee_id}/manage", status_code=303)


@app.post("/endpoint")
async def receive_info(request: Request):
    body = await request.body()
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    hardware = data.get("HARDWARE", {})

    with Session(engine) as session:
        ordi = session.exec(
            select(Ordinateur).where(Ordinateur.mac_adress == hardware.get('mac_adress', ""))
        ).first()

        if ordi is None:
            ordi = Ordinateur()

        ordi.hostname = hardware.get("hostname", "")
        ordi.mb_serial = hardware.get('mb_serial', "")
        ordi.chassis_serial = hardware.get('chassis_serial', "")
        ordi.cpu = hardware.get('cpu', "")
        ordi.cpu_id = hardware.get('cpu_id', "")
        ordi.cpu_cores_number = hardware.get('cpu_cores_number', "")
        ordi.cpu_threads_number = hardware.get('cpu_threads_number', "")
        ordi.cpu_frequency_min = hardware.get('cpu_frequency_min', "")
        ordi.cpu_frequency_cur = hardware.get('cpu_frequency_cur', "")
        ordi.cpu_frequency_max = hardware.get('cpu_frequency_max', "")
        ordi.gpu_model = hardware.get('gpu_model', "")
        ordi.mac_adress = hardware.get('mac_adress', "")
        ordi.ram_size = hardware.get('ram_size', "")
        ordi.ram_number = hardware.get('ram_number', "")
        ordi.ram_slots_number = hardware.get('ram_slots_number', "")
        ordi.ram_gen = hardware.get('ram_gen', "")
        ordi.ipv4 = hardware.get('ipv4', "")
        ordi.routing = hardware.get('routing', "")

        software = data.get("SOFTWARE", {})
        ordi.os = software.get('os', "")
        ordi.arch = software.get('arch', "")
        ordi.desktop = software.get('desktop', "")
        ordi.wm = software.get('wm', "")
        ordi.kernel = software.get('kernel', "")

        if ordi.id:
            for old_part in session.exec(
                select(Partition).where(Partition.ordinateur_id == ordi.id)
            ).all():
                session.delete(old_part)

        for part_data in hardware.get('partitions', []):
            ordi.partitions = ordi.partitions or []
            ordi.partitions.append(Partition(
                nom=part_data.get('nom', 'N/A'),
                fstype=part_data.get('fstype', 'N/A'),
                total_size=part_data.get('total_size', 'N/A'),
                used_space=part_data.get('used_space', 'N/A'),
                mountpoint=part_data.get('mountpoint', 'N/A')
            ))

        session.add(ordi)
        session.commit()

    return {"status": "ok"}


@app.get("/status")
async def get_status():
    with Session(engine) as session:
        ordis = session.exec(select(Ordinateur)).all()
        if not ordis:
            return {"status": "no_data", "message": "Aucune donnée reçue"}
        return {"status": "ok", "count": len(ordis)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
