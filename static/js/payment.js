function startPayment(amount, url_after_success){

    fetch("/create-payment/", {
        method: "POST",
        headers: {
            "X-CSRFToken": getCSRFToken()
        },
        body: new URLSearchParams({
            "amount": amount
        })
    })
    .then(res => res.json())
    .then(data => {

        var options = {
            "key": data.key,
            "amount": data.amount,
            "currency": "INR",
            "name": "Travel Booking",
            "order_id": data.order_id,

            "handler": function (response){

                fetch("/verify-payment/", {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": getCSRFToken()
                    },
                    body: new URLSearchParams(response)
                })
                .then(() => {
                    alert("Payment Successful!");
                    window.location.href = url_after_success;
                });
            }
        };

        var rzp = new Razorpay(options);
        rzp.open();
    });
}

function getCSRFToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]').value;
}