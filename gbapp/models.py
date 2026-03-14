from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class Partition(SQLModel, table=True):
    """Partition de disque (One-to-Many avec Ordinateur)."""
    id: int | None = Field(default=None, primary_key=True)
    nom: str = Field(index=True)
    fstype: str = Field(default="N/A")
    total_size: str = Field(default="N/A")
    used_space: str = Field(default="N/A")
    mountpoint: str = Field(default="N/A")
    ordinateur_id: int | None = Field(default=None, foreign_key="ordinateur.id")
    ordinateur: Optional["Ordinateur"] = Relationship(back_populates="partitions")


class EmployeeOrdi(SQLModel, table=True):
    """Table de liaison Many-to-Many entre Employee et Ordinateur."""
    employee_id: int | None = Field(default=None, foreign_key="employee.id", primary_key=True)
    ordi_id: int | None = Field(default=None, foreign_key="ordinateur.id", primary_key=True)


class Employee(SQLModel, table=True):
    """Employé avec relation Many-to-Many vers Ordinateur."""
    id: int | None = Field(default=None, primary_key=True)
    first_name: str = Field(index=True)
    family_name: str = Field(index=True)
    ordis: list["Ordinateur"] = Relationship(back_populates="employees", link_model=EmployeeOrdi)


class Ordinateur(SQLModel, table=True):
    """Ordinateur avec infos hardware/software et relations."""
    id: int | None = Field(default=None, primary_key=True)
    partitions: list["Partition"] = Relationship(back_populates="ordinateur")
    employees: list["Employee"] = Relationship(back_populates="ordis", link_model=EmployeeOrdi)
    
    # Hardware
    hostname: str = Field(index=True)
    mb_serial: str = Field(index=True)
    mac_adress: str = Field(index=True)
    chassis_serial: str = Field(index=True)
    cpu: str = Field(index=True)
    cpu_id: str = Field(index=True)
    cpu_cores_number: str = Field(index=True)
    cpu_threads_number: str = Field(index=True)
    cpu_frequency_min: str = Field(index=True)
    cpu_frequency_cur: str = Field(index=True)
    cpu_frequency_max: str = Field(index=True)
    gpu_model: str = Field(index=True)
    ram_slots_number: str = Field(index=True)
    ram_number: str = Field(index=True)
    ram_size: str = Field(index=True)
    ram_gen: str = Field(index=True)
    ipv4: str = Field(index=True)
    routing: str = Field(index=True)
    
    # Software
    os: str = Field(index=True)
    arch: str = Field(index=True)
    desktop: str = Field(index=True)
    wm: str = Field(index=True)
    kernel: str = Field(index=True)
