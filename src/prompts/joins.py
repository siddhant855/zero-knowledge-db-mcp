from mcp.server.fastmcp import FastMCP
from mcp.types import PromptMessage, TextContent

def register_joins(mcp: FastMCP):
    pass

    @mcp.prompt(name="join_invoice_hdr_t_order_dtl", description="Explain the relationship between invoice_hdr and t_order_dtl")
    def prompt_join_invoice_hdr_t_order_dtl() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: invoice_hdr connects to t_order_dtl via invoice_hdr.order_id = t_order_dtl.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `invoice_hdr`
JOIN `t_order_dtl` ON `invoice_hdr`.`order_id` = `t_order_dtl`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the invoice_hdr domain and the t_order_dtl domain."""
                )
            )
        ]

    @mcp.prompt(name="join_payment_hist_invoice_hdr", description="Explain the relationship between payment_hist and invoice_hdr")
    def prompt_join_payment_hist_invoice_hdr() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: payment_hist connects to invoice_hdr via payment_hist.invoice_id = invoice_hdr.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `payment_hist`
JOIN `invoice_hdr` ON `payment_hist`.`invoice_id` = `invoice_hdr`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the payment_hist domain and the invoice_hdr domain."""
                )
            )
        ]

    @mcp.prompt(name="join_prod_mst_category_ref", description="Explain the relationship between prod_mst and category_ref")
    def prompt_join_prod_mst_category_ref() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: prod_mst connects to category_ref via prod_mst.category_id = category_ref.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `prod_mst`
JOIN `category_ref` ON `prod_mst`.`category_id` = `category_ref`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the prod_mst domain and the category_ref domain."""
                )
            )
        ]

    @mcp.prompt(name="join_prod_mst_supplier_ref", description="Explain the relationship between prod_mst and supplier_ref")
    def prompt_join_prod_mst_supplier_ref() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: prod_mst connects to supplier_ref via prod_mst.supplier_id = supplier_ref.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `prod_mst`
JOIN `supplier_ref` ON `prod_mst`.`supplier_id` = `supplier_ref`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the prod_mst domain and the supplier_ref domain."""
                )
            )
        ]

    @mcp.prompt(name="join_t_order_dtl_t_order_hdr", description="Explain the relationship between t_order_dtl and t_order_hdr")
    def prompt_join_t_order_dtl_t_order_hdr() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: t_order_dtl connects to t_order_hdr via t_order_dtl.order_id = t_order_hdr.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `t_order_dtl`
JOIN `t_order_hdr` ON `t_order_dtl`.`order_id` = `t_order_hdr`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the t_order_dtl domain and the t_order_hdr domain."""
                )
            )
        ]

    @mcp.prompt(name="join_t_order_dtl_prod_mst", description="Explain the relationship between t_order_dtl and prod_mst")
    def prompt_join_t_order_dtl_prod_mst() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: t_order_dtl connects to prod_mst via t_order_dtl.product_id = prod_mst.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `t_order_dtl`
JOIN `prod_mst` ON `t_order_dtl`.`product_id` = `prod_mst`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the t_order_dtl domain and the prod_mst domain."""
                )
            )
        ]

    @mcp.prompt(name="join_t_order_hdr_cust_mst", description="Explain the relationship between t_order_hdr and cust_mst")
    def prompt_join_t_order_hdr_cust_mst() -> list[PromptMessage]:
        return [
            PromptMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text="""Relationship: t_order_hdr connects to cust_mst via t_order_hdr.customer_id = cust_mst.id.
Confidence Score: 0.85

This join retrieves related data spanning these entities.

Canonical SQL Example:
SELECT * FROM `t_order_hdr`
JOIN `cust_mst` ON `t_order_hdr`.`customer_id` = `cust_mst`.`id`;

Use Case: Use this relationship when answering user queries that require data from both the t_order_hdr domain and the cust_mst domain."""
                )
            )
        ]
