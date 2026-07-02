document.addEventListener("DOMContentLoaded", function () {
    let cart = [];

    // DOM Target Bindings
    const searchInput = document.getElementById("product-search");
    const sizeSelect = document.getElementById("variant-size");
    const addItemBtn = document.getElementById("add-item-btn");
    const cartTbody = document.getElementById("cart-tbody");
    const clearCartBtn = document.getElementById("clear-cart-btn");

    // Summary Calculation Elements
    const discountInput = document.getElementById("discount-input");
    const summarySubtotal = document.getElementById("summary-subtotal");
    const summaryGst = document.getElementById("summary-gst");
    const summaryGrandTotal = document.getElementById("summary-grand-total");

    // Customer and Checkout elements
    const customerPhoneInput = document.getElementById("customer-phone");
    const generateInvoiceBtn = document.getElementById("generate-invoice-btn");

    // --- 🔍 Live Async Database Search Logic ---
    addItemBtn.addEventListener("click", async function () {
        const query = searchInput.value.trim();
        const targetedSize = sizeSelect.value;

        if (!query) return alert("Please enter a product name or barcode search string first.");

        try {
            const response = await fetch(`/api/products/search?q=${encodeURIComponent(query)}`);
            const matchedVariants = await response.json();

            if (matchedVariants.length === 0) {
                alert(`No products found matching "${query}" inside current inventory.`);
                return;
            }

            let exactMatch = matchedVariants.find(v => v.size === targetedSize);

            if (!exactMatch) {
                exactMatch = matchedVariants[0];
                alert(`Selected size variant not configured. Adding closest match: ${exactMatch.size} / ${exactMatch.color}`);
            }

            if (exactMatch.stock_qty <= 0) {
                alert(`Warning: Selected SKU variant (${exactMatch.name} - Size ${exactMatch.size}) reports 0 units in stock!`);
            }

            let existingCartItem = cart.find(item => item.variant_id === exactMatch.variant_id);
            if (existingCartItem) {
                existingCartItem.quantity += 1;
            } else {
                cart.push({
                    id: exactMatch.id,
                    variant_id: exactMatch.variant_id,
                    name: exactMatch.name,
                    basePrice: exactMatch.base_price,
                    gstPercent: exactMatch.gst_percent,
                    size: exactMatch.size,
                    color: exactMatch.color,
                    quantity: 1
                });
            }

            searchInput.value = "";
            renderCartUiTable();

        } catch (error) {
            console.error("Critical POS Lookup Failure:", error);
            alert("Error querying back-end pricing catalogs.");
        }
    });

    // --- 🧮 Pure Calculation & Interface Rendering ---
    function updateLedgerTotals() {
        if (cart.length === 0) {
            summarySubtotal.innerText = "₹0.00";
            summaryGst.innerText = "₹0.00";
            summaryGrandTotal.innerText = "₹0.00";
            return;
        }

        let subtotal = 0;
        let gstTotal = 0;

        cart.forEach(item => {
            let itemSub = item.basePrice * item.quantity;
            subtotal += itemSub;
            gstTotal += itemSub * (item.gstPercent / 100);
        });

        let discount = parseFloat(discountInput.value) || 0;
        let grandTotal = (subtotal + gstTotal) - discount;

        summarySubtotal.innerText = `₹${subtotal.toFixed(2)}`;
        summaryGst.innerText = `₹${gstTotal.toFixed(2)}`;
        summaryGrandTotal.innerText = `₹${Math.max(0, grandTotal).toFixed(2)}`;
    }

    function renderCartUiTable() {
        if (cart.length === 0) {
            cartTbody.innerHTML = `
                <tr id="empty-cart-row">
                    <td colspan="7" class="text-center py-5 text-muted">
                        <i class="fa-solid fa-basket-shopping fa-3x mb-3 text-light-hover d-block"></i>
                        Scan items or use the search field above to build an active invoice cart.
                    </td>
                </tr>`;
            updateLedgerTotals();
            return;
        }

        cartTbody.innerHTML = "";
        cart.forEach((item, index) => {
            let rowSub = item.basePrice * item.quantity;
            let rowTax = rowSub * (item.gstPercent / 100);
            let rowGross = rowSub + rowTax;

            let tr = document.createElement("tr");
            tr.innerHTML = `
                <td>
                    <div class="fw-bold text-dark">${item.name}</div>
                    <small class="text-muted">Color: ${item.color}</small>
                </td>
                <td class="text-center"><span class="badge bg-light text-dark border px-2.5 py-1">${item.size}</span></td>
                <td class="text-end">₹${item.basePrice.toFixed(2)}</td>
                <td>
                    <div class="input-group input-group-sm justify-content-center">
                        <button class="btn btn-outline-secondary btn-minus" data-index="${index}">-</button>
                        <input type="text" class="form-control text-center bg-white" value="${item.quantity}" style="max-width: 40px;" readonly>
                        <button class="btn btn-outline-secondary btn-plus" data-index="${index}">+</button>
                    </div>
                </td>
                <td class="text-end text-muted small">₹${rowTax.toFixed(2)}</td>
                <td class="text-end fw-bold text-dark">₹${rowGross.toFixed(2)}</td>
                <td class="text-center">
                    <button class="btn btn-sm btn-link text-danger border-0 btn-delete" data-index="${index}">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </td>
            `;
            cartTbody.appendChild(tr);
        });

        updateLedgerTotals();
    }

    // --- 🛒 Array Manipulation Interactions ---
    cartTbody.addEventListener("click", function (e) {
        let target = e.target;
        let index = target.getAttribute("data-index") || target.parentElement.getAttribute("data-index");
        if (index === null) return;
        index = parseInt(index);

        if (target.classList.contains("btn-plus") || target.parentElement.classList.contains("btn-plus")) {
            cart[index].quantity += 1;
        } else if (target.classList.contains("btn-minus") || target.parentElement.classList.contains("btn-minus")) {
            if (cart[index].quantity > 1) cart[index].quantity -= 1;
            else cart.splice(index, 1);
        } else if (target.classList.contains("btn-delete") || target.parentElement.classList.contains("btn-delete")) {
            cart.splice(index, 1);
        }
        renderCartUiTable();
    });

    discountInput.addEventListener("input", updateLedgerTotals);
    clearCartBtn.addEventListener("click", () => { cart = []; renderCartUiTable(); });

    // --- 💳 Transaction Commitment Post Execution ---
    generateInvoiceBtn.addEventListener("click", async function() {
        if (cart.length === 0) return alert("Cannot checkout an empty register instance matrix.");
        
        const paymentMode = document.querySelector('input[name="payment_mode"]:checked')?.value || 'Cash';
        
        const payload = {
            phone: customerPhoneInput.value.trim(),
            discount: parseFloat(discountInput.value) || 0,
            payment_mode: paymentMode,
            cart: cart
        };

        try {
            const checkoutResponse = await fetch('/api/billing/checkout', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            
            // 🔑 This is the variable name that must match below!
            const operationalResult = await checkoutResponse.json();

            if (operationalResult.success) {
                try {
                    // 1. 📝 Populate the thermal receipt hidden fields safely
                    document.getElementById("rec-bill-number").innerText = operationalResult.bill_number;
                    document.getElementById("rec-date").innerText = new Date().toLocaleString();
                    document.getElementById("rec-customer").innerText = customerPhoneInput.value.trim() || "Walking Customer";
                    document.getElementById("rec-payment").innerText = paymentMode;

                    // 2. 🛒 Reconstruct item rows
                    const recTbody = document.getElementById("rec-items-tbody");
                    recTbody.innerHTML = ""; 
                    cart.forEach(item => {
                        let tr = document.createElement("tr");
                        tr.innerHTML = `
                            <td>
                                <div>${item.name}</div>
                                <small>Size: ${item.size} | Price: ₹${item.basePrice.toFixed(2)}</small>
                            </td>
                            <td style="text-align: center;">${item.quantity}</td>
                            <td style="text-align: right;">₹${(item.basePrice * item.quantity).toFixed(2)}</td>
                        `;
                        recTbody.appendChild(tr);
                    });

                    // 3. 🧮 Populate pricing fields
                    document.getElementById("rec-subtotal").innerText = summarySubtotal ? summarySubtotal.innerText : "₹0.00";
                    document.getElementById("rec-gst").innerText = summaryGst ? summaryGst.innerText : "₹0.00";
                    document.getElementById("rec-discount").innerText = `₹${parseFloat(discountInput.value || 0).toFixed(2)}`;
                    document.getElementById("rec-grand-total").innerText = summaryGrandTotal ? summaryGrandTotal.innerText : "₹0.00";

                    // 4. 🖨️ ISOLATED PRINTING ENGINE (Bypasses parent page css completely)
                    const receiptContent = document.getElementById("thermal-receipt-print-area").innerHTML;
                    const printWindow = window.open('', '_blank', 'width=400,height=600');
                    
                    printWindow.document.write(`
                        <html>
                        <head>
                            <title>Print Receipt</title>
                            <!-- Import the same font styling styles directly into new isolated frame -->
                            <link rel="stylesheet" href="/static/css/style.css">
                        </head>
                        <body class="print-window-body" onload="window.print(); window.close();">
                            ${receiptContent}
                        </body>
                        </html>
                    `);
                    printWindow.document.close();

                } catch (printError) {
                    console.error("Print UI error:", printError);
                }

                // 5. 🧹 Reset POS layout interface values
                cart = [];
                if (discountInput) discountInput.value = 0;
                if (customerPhoneInput) customerPhoneInput.value = "";
                renderCartUiTable();
                
            } else {
                alert(`Transaction Error: ${operationalResult.message}`);
            }
        } catch (err) {
            console.error("Network synchronization abort:", err);
            alert("Critical infrastructure transmission failure.");
        }
    });
});