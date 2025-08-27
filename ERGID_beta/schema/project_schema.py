from sqlalchemy import create_engine, Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class ContractType(Base):
    __tablename__ = 'contract_types'
    id = Column(Integer, primary_key=True, autoincrement=True)
    type_name = Column(String, unique=True, nullable=False)
    description = Column(Text)
    projects = relationship('Project', back_populates='contract_type')

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True, autoincrement=True)
    contract_id = Column(String, unique=True)
    contract_type_id = Column(Integer, ForeignKey('contract_types.id'))
    project_name = Column(String)
    short_name = Column(String)
    sign_date = Column(Date)
    scope = Column(Text)
    value = Column(Integer)
    value_text = Column(Text)
    progress = Column(Text)
    start_date = Column(Date)
    end_date = Column(Date)
    launch_date = Column(Date)
    director = Column(String)
    manager = Column(String)
    investment_source = Column(String)
    kpi = Column(Text)
    notes = Column(Text)
    contract_type = relationship('ContractType', back_populates='projects')
    resources = relationship('ProjectResource', back_populates='project')
    benefits = relationship('ProjectBenefit', back_populates='project')
    applications = relationship('ProjectApplication', back_populates='project')
    risks = relationship('ProjectRisk', back_populates='project')
    commitments = relationship('ProjectCommitment', back_populates='project')
    products = relationship('ProjectProduct', back_populates='project')

class ProjectResource(Base):
    __tablename__ = 'project_resources'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    name = Column(String)
    role = Column(String)
    position = Column(String)
    responsibility = Column(String)
    project = relationship('Project', back_populates='resources')

class ProjectBenefit(Base):
    __tablename__ = 'project_benefits'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    benefit = Column(Text)
    project = relationship('Project', back_populates='benefits')

class ProjectApplication(Base):
    __tablename__ = 'project_applications'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    application = Column(Text)
    project = relationship('Project', back_populates='applications')

class ProjectRisk(Base):
    __tablename__ = 'project_risks'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    risk = Column(Text)
    project = relationship('Project', back_populates='risks')

class ProjectCommitment(Base):
    __tablename__ = 'project_commitments'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    commitment = Column(Text)
    project = relationship('Project', back_populates='commitments')

class ProjectProduct(Base):
    __tablename__ = 'project_products'
    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    product_name = Column(String)
    description = Column(Text)
    project = relationship('Project', back_populates='products')

# Example usage to create tables:
if __name__ == "__main__":
    engine = create_engine('sqlite:///ERGID_beta/ergid.db')
    Base.metadata.create_all(engine)
    print("Đã tạo các bảng ORM cho ERGID_beta/ergid.db")
