/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class RentalDashboard extends Component {
    static template = "odoo_equipment_rental.RentalDashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            active_count: 0,
            late_count: 0,
            available_products: 0,
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        const data = await this.orm.call("sale.order", "get_rental_dashboard_data", []);
        Object.assign(this.state, data);
    }

    openOrders(status) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: status === "late" ? "Locations en Retard" : "Locations Actives",
            res_model: "sale.order",
            views: [[false, "list"], [false, "form"]],
            domain: [["is_rental_order", "=", true], ["rental_status", "=", status]],
        });
    }
}

registry.category("actions").add("rental_dashboard_tag", RentalDashboard);
