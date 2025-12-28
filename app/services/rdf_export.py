from __future__ import annotations

from datetime import datetime, date
from decimal import Decimal

from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, Literal, BNode

from sqlalchemy.orm import Session

from app import models


BASE_IRI = "http://example.org/service-center#"


def _lit(v, datatype=None):
    if v is None:
        return None
    if isinstance(v, Decimal):
        v = float(v)
    if isinstance(v, datetime):
        return Literal(v.isoformat(), datatype=XSD.dateTime)
    if isinstance(v, date):
        return Literal(v.isoformat(), datatype=XSD.date)
    return Literal(v, datatype=datatype) if datatype is not None else Literal(v)


def _add_if(g: Graph, s, p, o):
    if o is None:
        return
    g.add((s, p, o))


def build_base_ontology(g: Graph) -> Namespace:
    SC = Namespace(BASE_IRI)
    g.bind("sc", SC)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)

    # Classes (as described in the coursework + helper class for M:N usage)
    for cls in ["Customer", "Device", "Repair", "Part", "Technician", "Supplier", "SupportTicket", "Symptom", "RepairPartUsage"]:
        g.add((SC[cls], RDF.type, OWL.Class))

    # Object properties (relations)
    for prop in ["owns", "hasRepair", "performs", "uses", "supplies", "hasTicket", "hasSymptom", "hasPartUsage", "usagePart"]:
        g.add((SC[prop], RDF.type, OWL.ObjectProperty))

    # Data properties
    for prop in [
        "fullName",
        "phone",
        "email",
        "brand",
        "model",
        "serialNo",
        "status",
        "receivedAt",
        "closedAt",
        "laborCost",
        "sku",
        "partName",
        "unitPrice",
        "stockQty",
        "symptomText",
        "ticketChannel",
        "ticketCreatedAt",
        "warrantyStatus",
        "warrantyExpiresAt",
        "qty",
        "priceAtUse",
    ]:
        g.add((SC[prop], RDF.type, OWL.DatatypeProperty))

    return SC


def export_all_to_turtle(db: Session) -> str:
    g = Graph()
    SC = build_base_ontology(g)

    # Customers
    for c in db.query(models.Customer).all():
        c_uri = SC[f"customer/{c.customer_id}"]
        g.add((c_uri, RDF.type, SC.Customer))
        _add_if(g, c_uri, SC.fullName, _lit(c.fullname))
        _add_if(g, c_uri, SC.phone, _lit(c.phone))
        _add_if(g, c_uri, SC.email, _lit(c.email))

    # Suppliers
    for s in db.query(models.Supplier).all():
        s_uri = SC[f"supplier/{s.supplier_id}"]
        g.add((s_uri, RDF.type, SC.Supplier))
        _add_if(g, s_uri, SC.fullName, _lit(s.name))
        _add_if(g, s_uri, SC.phone, _lit(s.phone))
        _add_if(g, s_uri, SC.email, _lit(s.email))

    # Parts
    for p in db.query(models.Part).all():
        p_uri = SC[f"part/{p.part_id}"]
        g.add((p_uri, RDF.type, SC.Part))
        _add_if(g, p_uri, SC.sku, _lit(p.sku))
        _add_if(g, p_uri, SC.partName, _lit(p.name))
        _add_if(g, p_uri, SC.unitPrice, _lit(p.unit_price, datatype=XSD.decimal))
        _add_if(g, p_uri, SC.stockQty, _lit(p.stock_qty, datatype=XSD.integer))
        if p.supplier_id:
            s_uri = SC[f"supplier/{p.supplier_id}"]
            g.add((s_uri, SC.supplies, p_uri))

    # Technicians
    for t in db.query(models.Technician).all():
        t_uri = SC[f"technician/{t.technician_id}"]
        g.add((t_uri, RDF.type, SC.Technician))
        _add_if(g, t_uri, SC.fullName, _lit(t.fullname))
        _add_if(g, t_uri, SC.phone, _lit(t.phone))
        _add_if(g, t_uri, SC.email, _lit(t.email))

    # Devices
    for d in db.query(models.Device).all():
        d_uri = SC[f"device/{d.device_id}"]
        g.add((d_uri, RDF.type, SC.Device))
        _add_if(g, d_uri, SC.brand, _lit(d.brand))
        _add_if(g, d_uri, SC.model, _lit(d.model))
        _add_if(g, d_uri, SC.serialNo, _lit(d.serial_no))

        c_uri = SC[f"customer/{d.customer_id}"]
        g.add((c_uri, SC.owns, d_uri))

        # Latest warranty (from staging)
        w = (
            db.query(models.StgWarranty)
            .filter(models.StgWarranty.serial_no == d.serial_no)
            .filter(models.StgWarranty.error.is_(None))
            .order_by(models.StgWarranty.checked_at.desc())
            .first()
        )
        if w:
            _add_if(g, d_uri, SC.warrantyStatus, _lit(w.warranty_status))
            _add_if(g, d_uri, SC.warrantyExpiresAt, _lit(w.expires_at))

    # Tickets + symptoms
    for t in db.query(models.SupportTicket).all():
        t_uri = SC[f"ticket/{t.ticket_id}"]
        g.add((t_uri, RDF.type, SC.SupportTicket))
        _add_if(g, t_uri, SC.ticketChannel, _lit(t.channel))
        _add_if(g, t_uri, SC.ticketCreatedAt, _lit(t.created_at))
        _add_if(g, t_uri, SC.status, _lit(t.status))

        d_uri = SC[f"device/{t.device_id}"]
        g.add((d_uri, SC.hasTicket, t_uri))

        # Symptom as an individual (minimal)
        symptom_bnode = BNode()
        g.add((symptom_bnode, RDF.type, SC.Symptom))
        _add_if(g, symptom_bnode, SC.symptomText, _lit(t.symptoms))
        g.add((t_uri, SC.hasSymptom, symptom_bnode))

    # Repairs + usage
    for r in db.query(models.RepairOrder).all():
        r_uri = SC[f"repair/{r.repair_id}"]
        g.add((r_uri, RDF.type, SC.Repair))
        _add_if(g, r_uri, SC.status, _lit(r.status))
        _add_if(g, r_uri, SC.receivedAt, _lit(r.received_at))
        _add_if(g, r_uri, SC.closedAt, _lit(r.closed_at))
        _add_if(g, r_uri, SC.laborCost, _lit(r.labor_cost, datatype=XSD.decimal))

        d_uri = SC[f"device/{r.device_id}"]
        g.add((d_uri, SC.hasRepair, r_uri))

        if r.technician_id:
            t_uri = SC[f"technician/{r.technician_id}"]
            g.add((t_uri, SC.performs, r_uri))

        # Parts usage (M:N): both direct link "uses" and detailed node with qty/price
        usages = db.query(models.RepairPart).filter(models.RepairPart.repair_id == r.repair_id).all()
        for u in usages:
            p_uri = SC[f"part/{u.part_id}"]
            g.add((r_uri, SC.uses, p_uri))

            u_node = BNode()
            g.add((u_node, RDF.type, SC.RepairPartUsage))
            g.add((r_uri, SC.hasPartUsage, u_node))
            g.add((u_node, SC.usagePart, p_uri))
            _add_if(g, u_node, SC.qty, _lit(u.qty, datatype=XSD.integer))
            _add_if(g, u_node, SC.priceAtUse, _lit(u.price_at_use, datatype=XSD.decimal))

    return g.serialize(format="turtle")
