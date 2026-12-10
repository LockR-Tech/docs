# Unit test cases of the DDSLMS backend (Report 5 - Unit Test), written from the sequence diagrams of Report 4.
# One entry per function sheet = one service message drawn in a Report 4 sequence diagram:
#   method : the message exactly as drawn on the diagram (name and parameters)
#   fig    : the Report 4 figure that draws it
#   uc     : the user requirement (Report 3, 2.2.2) the sequence realises
# Each test line: "TestClass#testMethod | type | preconditions ; ... | inputs ; ... | return ; ... | exception ; ... | log"
#   inputs  : one value per parameter of the message ("param = value")
#   return  : the return message of the diagram, with the value the test checks
#   type    : N (normal), A (abnormal), B (boundary).  Results (P / F / untested) come from the real surefire run.

FUNCS = []


def F(uc, fig, target, method, desc, pre, tests):
    FUNCS.append(dict(uc=uc, fig=fig, target=target, method=method, desc=desc, pre=pre, tests=tests))


# ============================================================== 3.1 Authentication
F("UC03 Sign In", "Figure 3.1.2: Sign in with Password", "AuthService", "login(LoginRequest)",
  "Find the account by email / phone, check ACTIVE status and password, load roles and issue the token pair.",
  "Auth account exists", """
AuthServiceAdminAccessTest#adminWithOtherRolesGetsAppSessionWithoutAdmin|N|Roles ADMIN + DRONE_TECHNICIAN|request.identifier = registered email;request.password = correct password|AuthResponse: issue(userId, accountId, roles) with roles = {DRONE_TECHNICIAN}
AuthServiceDeleteAccountTest#releasedEmailAndPhoneCanBeUsedForNewAccount|N|Old account DELETED;New account created with the same email|request.identifier = registered email;request.password = password of the new account|AuthResponse: userId of the new account
AuthServiceAdminAccessTest#adminCannotGetTokenFromPasswordOnlyLogin|A|Role ADMIN only|request.identifier = registered email;request.password = correct password|No TokenPair issued|BusinessException ADMIN_AUTH_2FA_REQUIRED
AuthServiceDeleteAccountTest#deletedAccountCannotSignInAgain|A|Status DELETED|request.identifier = email / phone of the deleted account;request.password = correct password|No TokenPair issued|BusinessException AUTH_INVALID
AuthServiceAdminAccessTest#suspendedAccountCannotLoginOrRefresh|A|Status INACTIVE|request.identifier = registered email;request.password = correct password|No TokenPair issued|BusinessException AUTH_INVALID
""")

F("UC03 Sign In", "Figure 3.1.4: Administrator Sign in with 2FA", "AuthService", "adminLogin(body) / verifyAdmin2fa(body)",
  "Step 1 checks the admin password and sends the ADMIN_2FA OTP with a temp token; step 2 checks the OTP and issues the tokens.",
  "Account with role ADMIN", """
AuthServiceAdminAccessTest#adminStillGetsTokenAfterTwoFactor|N|Status ACTIVE|body.email = admin email;body.password = correct password;body.tempToken = temp token of step 1;body.otp = correct OTP|requiresTwoFactor, tempToken, maskedEmail;accessToken, refreshToken, fullName
AuthServiceAdminAccessTest#wrongOtpKeepsTempTokenSoAdminCanRetry|A|Status ACTIVE|body.tempToken = temp token of step 1;body.otp = wrong OTP, then correct OTP|Temp token still valid;accessToken, refreshToken, fullName|ADMIN_AUTH_OTP_INVALID (remaining attempts)
AuthServiceAdminAccessTest#tooManyWrongOtpsInvalidateTempToken|B|Status ACTIVE;Max OTP attempts = 5|body.tempToken = temp token of step 1;body.otp = wrong OTP 5 times, then correct OTP|Temp token invalidated|ADMIN_AUTH_OTP_INVALID (remaining attempts);AUTH_TEMP_TOKEN_INVALID
AuthServiceAdminAccessTest#tempTokenIsConsumedOnlyAfterSuccessfulOtp|B|Status ACTIVE|body.tempToken = temp token already used;body.otp = correct OTP|Temp token consumed after success|AUTH_TEMP_TOKEN_INVALID
AuthServiceAdminAccessTest#inactiveAdminCannotStartTwoFactorLogin|A|Status INACTIVE|body.email = admin email;body.password = correct password|sendOtp(email, ADMIN_2FA) not called|AUTH_INVALID
""")

F("UC03 Sign In", "Figure 3.1.4: Administrator Sign in with 2FA", "EmailOtpService", "sendOtp(email, ADMIN_2FA)",
  "Generate the one-time code, store its hash with the expiry and send the OTP e-mail through SMTP.",
  "SMTP channel mocked", """
EmailOtpServiceTest#defaultOtpHasSixDigitsAndExpiresInFiveMinutes|N|Default settings|email = 'User@Mail.com';purpose = EMAIL_LOGIN|OTP e-mail sent: 6 digits, valid 300 s ('5 phút')
EmailOtpServiceTest#otpLengthAndExpiryFollowAdminSettings|B|Admin set OTP length 8, expiry 600 s|email = 'user@mail.com';purpose = PASSWORD_RESET|OTP e-mail sent: 8 digits, valid 600 s ('10 phút')
EmailOtpServiceTest#otpEmailIsLightInlineStyledSoDarkModeClientsKeepItReadable|N||purpose = ADMIN_2FA;code = '123456'|OTP e-mail: inline light style, DDSLMS logo, code shown
EmailOtpServiceTest#expiryTextFallsBackToSecondsWhenNotWholeMinutes|B||expiry = 90 s / 60 s|Expiry text '90 giây' / '1 phút'
EmailOtpServiceTest#maskEmailKeepsEnoughToTraceButNotEnoughToIdentify|N||email = 'an@example.com' / null / 'khong-co-a-cong'|maskedEmail = 'a***@example.com' / '***'||||E-mail masked in the log
""")

F("UC03 Sign In", "Figure 3.1.5: Refresh Token and Sign out", "AuthService", "refresh(request)",
  "Check the stored refresh-token hash, revoke it and issue a new token pair with the roles of the session.",
  "Refresh token stored", """
AuthServiceAdminAccessTest#refreshOfTwoFactorSessionKeepsAdmin|N|Session opened with 2FA (roles ADMIN + DRONE_TECHNICIAN)|request.refreshToken = valid refresh token|AuthResponse: issue(userId, accountId, roles) with ADMIN kept
AuthServiceAdminAccessTest#refreshOfAppSessionNeverRegainsAdmin|N|App session of an ADMIN + LOCKER_TECHNICIAN account|request.refreshToken = valid refresh token|AuthResponse: roles = {LOCKER_TECHNICIAN, CUSTOMER}, no ADMIN
AuthServiceAdminAccessTest#refreshOfAppSessionForAdminOnlyAccountIsRejected|A|App session of an ADMIN-only account|request.refreshToken = valid refresh token|No TokenPair issued|ADMIN_AUTH_2FA_REQUIRED
""")

# ============================================================== 3.2 Profile and User Management
F("UC16 Manage Accounts", "Figure 3.2.3: Administrator Creates and Deactivates a User", "UserProfileService", "updateStatus(id, INACTIVE)",
  "Admin deactivates a user: auth-service revokes the refresh tokens first, then the profile status is saved.",
  "Admin signed in", """
UserControllerAdminTest#suspendingPushesStatusToAuthBeforeProfile|N|User ACTIVE|id = 5;status = 'INACTIVE'|updateStatus(userId, INACTIVE) sent to AuthClient first;UserSummary: status INACTIVE
UserProfileServiceAdminTest#updateStatusNormalizesCase|N|User ACTIVE|id = 5;status = ' inactive '|UserSummary: status INACTIVE
AuthServiceAdminAccessTest#suspendingAccountRevokesRefreshTokens|N|Account ACTIVE with 2 refresh tokens|id = 10;status = 'inactive'|Refresh tokens revoked (revokedTokens = 2)
AuthServiceAdminAccessTest#reactivatingAccountDoesNotTouchTokens|N|Account INACTIVE|id = 10;status = 'ACTIVE'|Status ACTIVE, tokens untouched
UserControllerAdminTest#statusIsRequired|A||id = 5;status = null|UserProfileService not called|USER_STATUS_INVALID
UserProfileServiceAdminTest#updateStatusRejectsMissingOrUnknownValue|A||id = 5;status = null / 'null'|Profile not saved|USER_STATUS_INVALID
AuthServiceAdminAccessTest#unknownAccountStatusIsRejected|A||id = 10;status = 'BANNED'|Status unchanged|AUTH_STATUS_INVALID
UserControllerAdminTest#authOutageLeavesProfileUntouched|A|auth-service down|id = 5;status = 'INACTIVE'|Profile status unchanged|AUTH_SYNC_FAILED
AuthServiceAdminAccessTest#statusUpdateForProfileWithoutLoginIsNoOp|B|Profile without login account|id = 99;status = 'INACTIVE'|accountExists = false, nothing revoked
""")

# ============================================================== 3.3 Store Management and Nearby Stores
F("UC07 Search Lockers & Stores", "Figure 3.3.2: Find Nearby Stores", "StoreService", "nearby(lat, lng, radiusKm)",
  "Return the stores within the radius of the customer's position, sorted by distance.",
  "Stores with GPS exist", """
StoreServiceNearbyTest#defaultRadiusIsTenKilometres|N|Default settings (10 km)|lat = 10.77;lng = 106.70;radiusKm = null|stores sorted by distance: only the store within 10 km
StoreServiceNearbyTest#defaultRadiusFollowsAdminSettingButExplicitRadiusWins|B|Admin set default radius 25.5 km|lat = 10.77;lng = 106.70;radiusKm = null / 5.0|stores sorted by distance: 2 stores (25.5 km) / 1 store (5 km)
""")

# ============================================================== 3.4 Locker and Box Management
F("UC17 Manage Lockers & Boxes", "Figure 3.4.2: Create Locker and Box Grid", "LockerService", "createBoxesBatch(lockerId, request)",
  "Create the box grid of a locker from an explicit list or a number range; box numbers must be unique.",
  "Locker exists", """
LockerServiceBoxBatchTest#createBoxesBatch_ExplicitList_Success|N|Box numbers 1-3 free|lockerId = 1;request.items = boxes 1, 2, 3 (SMALL / MEDIUM / LARGE)|List<CellResponse>: 3 boxes;locker.layout.updated published
LockerServiceBoxBatchTest#createBoxesBatch_RangeGenerator_Success|N|Box numbers 5-6 free|lockerId = 1;request.startNumber = 5, count = 2, MEDIUM|List<CellResponse>: boxes 5 and 6
LockerServiceBoxBatchTest#createBoxesBatch_DuplicateInRequest_ThrowsBusinessException|A||lockerId = 1;request.items = box number 1 twice|No box saved|DUPLICATE_BOX_NUMBER
""")

# ============================================================== 3.5 Send Parcel
F("UC08 Send Parcel via Locker", "Figure 3.5.2: Create Send Order", "OrderService", "createSend(request, userId)",
  "Create a SEND order: check the receiver, reserve a box, price the storage time and apply vouchers / points.",
  "Customer signed in;Locker online with free boxes", """
OrderServiceSendStorageTest#appWithoutHoursKeepsTheIncluded48AndFlatFee|N||request.storageHours = null;userId = 44|OrderResponse (code, PIN, price): price 15,000, storage 48 h
OrderServiceSendStorageTest#storageHoursAbove48AreChargedLikeRentingTheCell|B||request.storageHours = 72;userId = 44|OrderResponse (code, PIN, price): price 65,000 (24 h over, day cap 50,000)
OrderServiceSendStorageTest#hoursOutsideIncludedToMaxAreRejected|B||request.storageHours = 24 / 200;userId = 44|No order created|SEND_STORAGE_HOURS_INVALID
OrderServiceBenefitsTest#sendOrderWithVoucherAndPointsChargesOnlyTheRest|N|Voucher GIAM5K saved;Customer has points|request.voucherCode = 'giam5k';request.points = 30;userId = 44|OrderResponse (code, PIN, price): original 15,000, discount 5,000, points 3,000, total 7,000
OrderServiceBenefitsTest#orderFullyCoveredByDiscountsIsPaidImmediately|B|Voucher FREE 10,000;Customer has points|request.voucherCode = 'FREE';request.points = 50;userId = 44|OrderResponse (code, PIN, price): total 0, paymentStatus PAID
OrderServiceBenefitsTest#lockerScopedVoucherCannotBeUsedAtAnotherLocker|A|Voucher TUTV only for another locker|request.voucherCode = 'TUTV';userId = 44|No order created|PROMOTION_INVALID
OrderServiceBenefitsTest#sendOrderLinksExistingReceiverAccountByEmail|N|Receiver e-mail has an account|request.receiverEmail = ' Receiver@gmail.com ';userId = 44|OrderResponse (code, PIN, price): receiverUserId = 88;requestNotification(receiver, incoming order)
OrderServiceBenefitsTest#sendOrderRequiresAValidReceiverEmail|A||request.receiverEmail = null / '  ' / 'nhan@';userId = 44|No order created|RECEIVER_EMAIL_REQUIRED;RECEIVER_EMAIL_INVALID
OrderServiceSendStorageTest#sendingToYourOwnAccountIsRejectedBeforeAnythingIsReserved|A|Receiver e-mail belongs to the sender|request.receiverEmail = sender's e-mail;userId = 44|No box reserved, no order saved|SEND_TO_SELF
OrderServiceSendStorageTest#receiverPhoneOfYourOwnAccountIsRejectedToo|A|Receiver phone belongs to the sender|request.receiverPhone = sender's phone;userId = 44|No order created|SEND_TO_SELF
OrderServiceSendStorageTest#hiddenDemoLockerRejectsNewSendOrder|A|Locker hidden from the customer (DEMO)|request.lockerId = 5;userId = 44|No order created|LOCKER_NOT_AVAILABLE
OrderServiceSendStorageTest#lockerWithoutTechnicianRejectsNewSendOrder|A|Locker paused: NO_TECHNICIAN|request.lockerId = 5;userId = 44|No order created|LOCKER_NO_TECHNICIAN
OrderServiceBenefitsTest#creatingUnpaidSendOrderDoesNotEmailTheReceiverYet|B||request.voucherCode = null;request.points = null;userId = 44|Order INITIALIZED, receiver not e-mailed yet
""")

F("UC08 Send Parcel via Locker", "Figure 3.5.2: Create Send Order", "OrderBenefitService", "applyVouchers(order, codes, lockerId)",
  "Apply the voucher codes of an order being created: locker scope, usage limits, minimum amount and held claims.",
  "Order being created", """
OrderBenefitServiceTest#pricingAppliesVoucherFirstThenPointsOnTheRemainder|N|Voucher GIAM5K saved by the customer|order.price = 20,000;codes = ['GIAM5K'];lockerId = 5|Order total: voucher first, points on the remainder
OrderBenefitServiceTest#droneVoucherIsCheckedAgainstTheSourceLockerNotTheDestination|N|Drone order, source locker 7|order.price = 15,000;codes = ['TUTV'];lockerId = 7 (source locker)|Order total 12,000
OrderBenefitServiceTest#lockerScopedVoucherIsRejectedWithoutTheMatchingLocker|A|Voucher TUTV only for locker 7|order.price = 15,000;codes = ['TUTV'];lockerId = null / 5|Voucher not applied|PROMOTION_INVALID
OrderBenefitServiceTest#numberOfVouchersPerOrderFollowsTheAdminSetting|B|Max 1 voucher per order|order.price = 15,000;codes = ['A', 'B'];lockerId = 5|Voucher not applied|BusinessException 'tối đa 1 mã'
OrderBenefitServiceTest#usageLimitsAreCheckedOnTheLockedPromotionRow|B|Usage 10 / 10 reached|order.price = 15,000;codes = ['HET'];lockerId = 5|Voucher not applied|BusinessException 'đã hết lượt'
OrderBenefitServiceTest#exchangeOnlyVoucherNeedsAHeldClaim|A|Exchange-only voucher not held|order.price = 15,000;codes = ['DOI10K'];lockerId = 5|Voucher not applied|BusinessException
""")

F("UC09 Make Payment", "Figure 3.5.2: Create Send Order", "OrderBenefitService", "redeemPoints(order, points)",
  "Use loyalty points on what is left after the vouchers; the total never goes below zero.",
  "Order being created", """
OrderBenefitServiceTest#pointsDiscountNeverExceedsWhatIsLeftAndTotalNeverGoesNegative|B|Points worth 50,000|order.total = 15,000;points = 500|pointsDiscount = 15,000, total = 0
OrderBenefitServiceTest#noPointsRequestedOrNothingLeftToPayDoesNotCallLoyalty|B||order.total = 15,000 / 0;points = null / 0 / 100|loyalty-service not called, pointsUsed = 0
OrderBenefitServiceTest#loyaltyOutageCreatesTheOrderWithoutPointsAndCompensates|A|loyalty-service down|order.total = 15,000;points = 100|Order kept without points, total 15,000;Redemption compensated
""")

# ============================================================== 3.6 VietQR Payment (SePay)
F("UC09 Make Payment", "Figure 3.6.2: Checkout with VietQR", "PaymentService", "checkout(userId, request)",
  "Create the VietQR payment for the outstanding amount of an order; retired or disabled methods are refused.",
  "Customer signed in;Order exists", """
PaymentServiceCheckoutTest#checkoutChargesOnlyOutstandingBalanceAfterRentalExtension|N|Rental extended after the first payment|userId = 44;request.orderId = rental order;request.method = SEPAY|PaymentResponse: amount = outstanding balance only
PaymentServiceCheckoutTest#topUpAfterExtensionIsLabelledAsAnAdditionalPayment|N|Rental extended after the first payment|userId = 44;request.orderId = rental order;request.method = SEPAY|PaymentResponse: labelled additional payment
PaymentServiceCheckoutTest#firstPaymentKeepsThePlainOrderLabel|N|No previous payment|userId = 44;request.orderId = new order;request.method = SEPAY|PaymentResponse: plain order label
PaymentServiceCheckoutTest#clientReasonWinsOverTheDerivedOne|N||userId = 44;request.method = SEPAY;request.reason = reason sent by the app|PaymentResponse: reason sent by the app
PaymentServiceCheckoutTest#clientReasonIsCappedBecauseItIsShownToTheCustomer|B||userId = 44;request.method = SEPAY;request.reason = very long text|PaymentResponse: reason cut to the maximum length
PaymentServiceCheckoutTest#paymentResponseExposesContentAndTimestamps|N||userId = 44;request.method = SEPAY|PaymentResponse: transfer content PAY-{orderId}-{code}, timestamps
PaymentServiceCheckoutTest#checkoutSelectsDroneReceiverOnlyForDroneDeliveryOrders|N|Drone delivery order|userId = 44;request.orderId = drone order;request.method = SEPAY|qrUrl, bankTransfer fields: drone receiver account
PaymentServiceCheckoutTest#checkoutKeepsDefaultReceiverForLockerOrders|N|Rental order|userId = 44;request.orderId = rental order;request.method = SEPAY|qrUrl, bankTransfer fields: default receiver account
PaymentServiceCheckoutTest#cashStaysPendingWhenAutoCompleteIsTurnedOff|B|Cash auto-complete off|userId = 44;request.method = CASH|PaymentResponse: status PENDING
PaymentServiceCheckoutTest#checkoutIsRefusedWhileTheOrderBoxIsBeingFixed|A|Box incident open on the order|userId = 44;request.method = SEPAY|No payment created|ORDER_BOX_INCIDENT_OPEN
PaymentServiceCheckoutTest#checkoutStillRejectsOrderWhenCompletedPaymentsAlreadyCoverTotal|B|Completed payments = order total|userId = 44;request.method = SEPAY|No payment created|ORDER_ALREADY_PAID
PaymentServiceCheckoutTest#checkoutRejectsMethodDisabledByAdminBeforeLookingUpOrder|A|Method disabled by the admin|userId = 44;request.method = disabled method|Order not looked up|PAYMENT_METHOD_DISABLED
PaymentServiceCheckoutTest#checkoutRejectsRetiredMethodsBeforeLookingUpOrder|A||userId = 44;request.method = VNPAY|Order not looked up|PAYMENT_METHOD_UNSUPPORTED
PaymentServiceMoneyRulesTest#walletCheckoutIsRejectedAsRetiredMethod|A||userId = 44;request.method = WALLET|No payment saved|PAYMENT_METHOD_UNSUPPORTED
""")

F("UC09 Make Payment", "Figure 3.6.2: Checkout with VietQR", "SepayService", "generateVietQrUrl(payment) / bankTransfer(payment)",
  "Build the VietQR transfer data of a payment: receiver bank account and transfer content.",
  "Payment PENDING", """
SepayServiceTest#bankTransferCarriesReceiverAccountAndTransferContentForSepay|N|Receiver account configured|payment.method = SEPAY;payment.referenceId = order reference|qrUrl, bankTransfer fields: receiver account, transfer content
SepayServiceTest#dronePaymentUsesItsOwnReceiverAndKeepsItInTheStoredQr|N|Drone receiver account configured|payment.method = SEPAY;payment.orderType = DRONE_DELIVERY|qrUrl, bankTransfer fields: drone receiver account kept in the stored QR
SepayServiceTest#lockerPaymentContinuesUsingTheDefaultReceiver|N||payment.method = SEPAY;payment.orderType = SEND / RENTAL|qrUrl, bankTransfer fields: default receiver account
SepayServiceTest#bankTransferIsAbsentForOtherMethodsOrWithoutReceiverAccount|B|No receiver account / other method|payment.method = CASH|No bankTransfer fields
SepayServiceTest#testBuildCheckoutFieldsAndSignature|N|SePay keys configured|payment.referenceId = 'PAY-...';payment.amount = 100,000|Checkout fields with signature
""")

F("UC09 Make Payment", "Figure 3.6.3: SePay Webhook Completes the Payment", "PaymentService", "handleSepayWebhook(body, auth)",
  "Record an incoming SePay transfer once per bank transaction and complete the payment it pays for.",
  "Payment PENDING with reference PAY-55", """
PaymentServiceAccessTest#verifiedWebhookCompletesOrderPayment|N|Payment amount 20,000|body.content = 'PAY-55-1';body.transferAmount = 20,000;auth = valid Apikey|completeTransfer(payment, amount, ref): payment COMPLETED
PaymentServiceMoneyRulesTest#webhookLocksTheBankTransactionAndPublishesOnlyAfterCommit|N||body.content = 'PAY-55';body.transferAmount = 15,000;body.id = 'FT009';auth = valid Apikey|Bank transaction FT009 locked;payment.completed {orderId, paymentId} published after commit
PaymentServiceMoneyRulesTest#rolledBackWebhookPublishesNothing|A|Transaction rolled back|body.content = 'PAY-55';body.transferAmount = 15,000;body.id = 'FT010';auth = valid Apikey|payment.completed not published
PaymentServiceMoneyRulesTest#underpaidTransferIsRecordedAtTheAmountActuallyReceived|B|Payment amount 15,000|body.transferAmount = less than the amount;auth = valid Apikey|Payment recorded at the amount received
PaymentServiceMoneyRulesTest#topUpTransferWithTheSameContentBecomesANewPayment|B|First transfer of 1,000 recorded|body.content = 'PAY-55';body.transferAmount = 14,000;body.id = 'FT002';auth = valid Apikey|Second transfer recorded as a new payment
PaymentServiceMoneyRulesTest#sameBankTransactionDeliveredTwiceIsRecordedOnce|B||body.id = same bank transaction twice;auth = valid Apikey|existing payment (idempotent): recorded once
PaymentServiceMoneyRulesTest#outgoingTransferIsIgnored|A||body.transferType = out;auth = valid Apikey|Transfer ignored
PaymentServiceMoneyRulesTest#webhookWithoutAmountDoesNotMarkAnythingPaid|A||body.transferAmount = missing;auth = valid Apikey|Payment stays PENDING
""")

F("UC09 Make Payment", "Figure 3.6.3: SePay Webhook Completes the Payment", "SepayService", "verifyWebhook(body, auth) / extractReferenceId",
  "Check the API key / signature of the SePay call and read the payment reference from the transfer content.",
  "SePay webhook received", """
SepayServiceTest#testVerifyWebhookWithApiKey|N|API key configured|body = transfer;auth = 'Apikey <key>'|true (webhook accepted)
SepayServiceTest#webhookIsRejectedWhenKeysAreNotConfigured|A|Keys not configured|body = transfer;auth = 'Apikey <key>'||SEPAY_INVALID_SIGNATURE
SepayServiceTest#signedCallbackIsAcceptedOnlyWithMatchingSignature|A|Secret key configured|body = callback;auth = wrong signature|false (callback rejected)
SepayServiceTest#testExtractReferenceIdFromContent|N||body.content = transfer content with PAY-... code|Reference id extracted
""")

# ============================================================== 3.7 Drop and Pick Up Parcel at the Kiosk
F("UC15 Pick Up Parcel", "Figure 3.7.2: Open Box with PIN at the Kiosk", "IotService", "unlockWithCode(request)",
  "Kiosk sends the 6-digit code: find the order, check access, send the open command and update the order.",
  "Kiosk of locker 7;Cabinet online", """
IotServiceTest#unlockWithCodeCompletesOrderWhenPickingUpFromStoring|N|Order STORING at locker 7|request.lockerId = 7;request.code = pickup PIN|result SUCCESS: box opened;pickedUp(orderId): order COMPLETED
IotServiceTest#unlockWithCodeStillCompletesSendPickup|N|SEND order STORING|request.lockerId = 7;request.code = pickup PIN|result SUCCESS: box opened;pickedUp(orderId): order COMPLETED
IotServiceTest#unlockCompletesOrderWhenPickingUpFromReturned|N|Order RETURNED|request.lockerId = 7;request.code = pickup PIN|result SUCCESS: box opened;pickedUp(orderId): order COMPLETED
IotServiceTest#unlockWithCodeAtDropOffRecordsOpeningAndAsksForConfirmation|N|SEND order INITIALIZED, PAID|request.lockerId = 7;request.code = send code|result SUCCESS: box opened;dropOpened(orderId), next step CONFIRM_DROP
IotServiceTest#unlockWithCodeOnActiveRentalReportsRentalAccess|N|Rental STORING|request.lockerId = 7;request.code = rental PIN|result SUCCESS: box opened, RENTAL_ACCESS
IotServiceTest#unlockWithCodeDoesNotCompleteOrderWhenDroppingOffAtInitialized|B|SEND order INITIALIZED, PAID|request.lockerId = 7;request.code = send code|Box opened, order not completed
IotServiceTest#unlockWithCodeDoesNotCompleteRentalOnReopen|B|Rental STORING|request.lockerId = 7;request.code = rental PIN (reopen)|Box opened, rental not completed
IotServiceTest#unlockWithCodeDeniesUnpaidDropOffWithoutLockingTheBox|A|SEND order INITIALIZED, UNPAID|request.lockerId = 7;request.code = send code|Box not opened, wrong-code count unchanged|ORDER_UNPAID
IotServiceTest#unlockWithCodeDeniesExpiredRental|A|Rental past its end time|request.lockerId = 7;request.code = rental PIN|Box not opened|RENTAL_EXPIRED
IotServiceTest#stuckBoxCannotBeOpenedOrReleasedWithTheCode|A|Box incident open on the order|request.lockerId = 7;request.code = pickup PIN|Box not opened|BOX_INCIDENT_OPEN
IotServiceTest#unlockWithCodeRejectsCodeAtWrongLocker|A|Order at another locker|request.lockerId = 7;request.code = PIN of locker 9|Box not opened|code invalid
IotServiceTest#wrongCodeAtKioskStillReadsAsInvalid|A||request.lockerId = 7;request.code = wrong code|Box not opened|code invalid
IotServiceTest#orderServiceOutageIsNotCountedAsWrongCode|A|order-service down|request.lockerId = 7;request.code = pickup PIN|Box not opened, not counted as a wrong code
IotServiceTest#unlockKeepsDoorOpenResultEvenWhenAutoCompleteFails|A|pickedUp(orderId) fails|request.lockerId = 7;request.code = pickup PIN|result SUCCESS kept (door open)
IotServiceTest#unlockWithCodeLogsClearTimeoutWhenCabinetNeverAnswers|A|Cabinet does not answer|request.lockerId = 7;request.code = pickup PIN|result TIMEOUT (wait unlock-wait-seconds)||Timeout logged with box and locker
IotServiceTest#unlockWithCodeLogsSendFailureSeparatelyFromTimeout|A|MQTT send fails|request.lockerId = 7;request.code = pickup PIN|result FAILED||Send failure logged apart from timeout
IotServiceTest#kioskIsBlockedAfterTooManyWrongCodes|B|Max 5 wrong codes|request.lockerId = 7;request.code = wrong code 5 times|Kiosk locked after the 5th wrong code|locked out
IotServiceTest#kioskStillOpensForARealCodeWhileLocked|B|Kiosk locked by wrong codes|request.lockerId = 7;request.code = real pickup PIN|result SUCCESS: box opened
IotServiceTest#codeOfAnotherLockerCountsAsWrongForTheCaller|A|Order at locker 9|request.lockerId = 7;request.code = PIN of locker 9, 5 times|Counted as wrong codes, kiosk locked|locked out
""")

F("UC15 Pick Up Parcel", "Figure 3.7.2: Open Box with PIN at the Kiosk", "CodeGuessGuard", "codeGuessGuard: slowed check (one code at a time)",
  "After 5 wrong codes the kiosk is slowed for 15 minutes: one code every 20 s, the right code still opens the box.",
  "Kiosk caller address known", """
CodeGuessGuardTest#locksAtTheConfiguredCountAndOpensAfterTheConfiguredTime|N|Max 5 wrong codes, lock 15 min|caller = kiosk address;code = wrong code 5 times;time = after 15 min|Locked;may check again after 15 min
CodeGuessGuardTest#rightCodeStillOpensWhileLockedAfterAShortWait|N|Kiosk locked|caller = kiosk address;code = right code;time = after 20 s wait|may check: go on with the code
CodeGuessGuardTest#whileLockedGuessingIsSlowedToOneCodePerWait|B|Kiosk locked|caller = kiosk address;code = any code;time = before 20 s|waiting time after a wrong code not over|E_IOT_PIN_LOCKED
CodeGuessGuardTest#whileLockedOnlyOneCodeIsCheckedAtATime|B|Kiosk locked|caller = kiosk address;code = two codes at the same time|Second code refused (busy)
CodeGuessGuardTest#wrongCodeWhileLockedExtendsTheLock|A|Kiosk locked|caller = kiosk address;code = wrong code|Lock restarted
CodeGuessGuardTest#occasionalMistakesOutsideTheWindowDoNotLock|B|Wrong codes far apart|caller = kiosk address;code = wrong code outside the window|Not locked
CodeGuessGuardTest#rightCodeDoesNotResetTheCount|B|4 wrong codes|caller = kiosk address;code = right code, then wrong code|Locked
CodeGuessGuardTest#callWithoutAddressIsNotLimited|B||caller = no address;code = many codes|Not limited
CodeGuessGuardTest#parallelAttemptsCannotExceedTheAllowedCount|B||caller = kiosk address;code = wrong codes in parallel|Count never above the limit
""")

F("UC36 Automate IoT & Alerts", "Figure 3.7.2: Open Box with PIN at the Kiosk", "LockerMqttService", "sendUnlockCommandAsync(lockerId, boxId)",
  "Publish the open command to the cabinet over MQTT and complete it with the result sent back by the Pi.",
  "MQTT broker connected", """
LockerMqttServiceTest#openCommandMatchesContract|N|Layout known|lockerId = 7;boxId = box 3|cabinet/{lockerId}/command/open {slotIndex} with boxId
LockerMqttServiceTest#openCommandWithoutLayoutStillCarriesBoxId|B|No layout|lockerId = 7;boxId = box 3|cabinet/{lockerId}/command/open with boxId only
LockerMqttServiceTest#cabinetResultCompletesPendingCommand|N|Open command pending|lockerId = 7;boxId = box 3;result = SUCCESS|result SUCCESS returned to the caller
LockerMqttServiceTest#doorStatusWithBoxIdUpdatesThatBox|N||lockerId = 7;door status with boxId|Door state of that box updated
LockerMqttServiceTest#doorStatusWithoutBoxIdIsResolvedBySlot|B||lockerId = 7;door CLOSED with slot only|Box found by slotIndex
LockerMqttServiceTest#doorStatusForUnknownSlotIsDropped|A||lockerId = 7;door status of an unknown slot|Message dropped
""")

F("UC08 Send Parcel via Locker", "Figure 3.7.3: Confirm Parcel Drop", "IotService", "confirmDropWithCode(request)",
  "After the sender opened the box with the send code, the kiosk confirms the drop on behalf of the owner.",
  "SEND order PAID", """
IotServiceTest#confirmDropWithCodeConfirmsOnBehalfOfOwnerAfterRecentOpen|N|Box opened recently|request.lockerId = 7;request.code = send code|confirm(orderId): OrderResponse status STORING
IotServiceTest#confirmDropWithCodeRequiresARecentOpening|A|Box not opened recently|request.lockerId = 7;request.code = send code|box not opened recently|NOT_OPENED_RECENTLY
IotServiceTest#confirmDropWithCodeRejectsCodeFromAnotherLocker|A|Order at another locker|request.lockerId = 7;request.code = send code of locker 9|Drop not confirmed|code invalid
IotServiceTest#confirmDropWithCodeRejectsOrderPastDropOff|A|Order already STORING|request.lockerId = 7;request.code = send code|Drop not confirmed|ORDER_STATUS_INVALID
""")

F("UC08 Send Parcel via Locker", "Figure 3.7.3: Confirm Parcel Drop", "OrderService", "confirm(orderId, userId)",
  "Check payment and drop opening, move the order to STORING, occupy the box, issue the pickup PIN and notify the receiver.",
  "SEND or RENTAL order exists", """
OrderServiceSendFlowTest#confirmSendAfterOpeningSwapsDropPinForPickupPin|N|SEND order PAID, box opened|orderId = 21;userId = 44 (sender)|OrderResponse: status STORING, box OCCUPIED, new pickup PIN
OrderServiceSendStorageTest#senderNoLongerSeesThePickupCodeAfterDropOff|N|SEND order PAID, box opened|orderId = 21;userId = 44 (sender)|OrderResponse: STORING, PIN / QR hidden from the sender
OrderServiceParcelNotificationTest#receiverAndSenderGetVietnameseMessagesWithLockerBoxAndLocalDeadline|N|Receiver reachable by app and e-mail|orderId = 33;userId = sender|notifyParcelReadyForReceiver (app / email): locker, box, deadline in Vietnam time
OrderServiceParcelNotificationTest#senderIsToldToShareTheCodeWhenNoChannelReachedTheReceiver|B|No channel reaches the receiver|orderId = 33;userId = sender|Sender asked to share the pickup code
OrderServiceRentalPaymentTest#confirmPaidRentalStartsDeadlineFromConfirmTime|N|RENTAL order PAID|orderId = rental;userId = renter|OrderResponse: status STORING, deadline from confirm time
OrderServiceSendStorageTest#pendingExtensionOnPaidInitializedOrderStillAllowsDropOff|B|SEND order PAID;Storage extension pending|orderId = 21;userId = 44|OrderResponse: status STORING, pendingExtensionHours = 24
OrderServiceSendFlowTest#confirmSendRejectsUnpaidOrder|A|SEND order UNPAID|orderId = 21;userId = 44|Order unchanged|ORDER_UNPAID
OrderServiceRentalPaymentTest#confirmRejectsUnpaidRental|A|RENTAL order UNPAID|orderId = rental;userId = renter|Order unchanged|ORDER_UNPAID
OrderServiceSendFlowTest#confirmSendRejectedWhenBoxWasNeverOpened|A|SEND order PAID, box never opened|orderId = 21;userId = 44|Order unchanged|ORDER_DROP_NOT_OPENED
""")

# ============================================================== 3.8 Rent Locker, Extend and End Rental
F("UC10 Rent Locker by Hours", "Figure 3.8.2: Create Rental Order", "OrderService", "createRental(request, userId)",
  "Reserve a free box of the cell type, price the hours by the real cell type and create the RENTAL order.",
  "Customer signed in;Locker online", """
OrderServiceRentalPaymentTest#createRentalPricesByTheRealCellTypeNotTheOneTheAppSends|N|STANDARD box available|request.cellType = XL (sent by the app);request.hours = 2;userId = 44|OrderResponse: priced as STANDARD, box RESERVED
OrderServiceRentalPaymentTest#createRentalKeepsDeadlineEmptyUntilCustomerActuallyStartsRental|N|Box available|request.hours = 2;userId = 44|OrderResponse: deadline empty until the rental starts
""")

F("UC10 Rent Locker by Hours", "Figure 3.8.3: Extend Rental", "OrderService", "extendRental(orderId, userId, hours)",
  "Settle overdue hours first, price the extra hours and ask the customer to pay the difference.",
  "RENTAL order of the customer", """
OrderServiceRentalPaymentTest#extendRentalMarksPreviouslyPaidRentalAsUnpaidUntilExtraChargeIsSettled|N|Rental STORING, PAID|orderId = rental;userId = 44;hours = 2|OrderResponse (new deadline, amount to pay): payment UNPAID until paid
OrderServiceRentalPaymentTest#extendingAnOverdueRentalChargesTheOverdueHoursFirst|B|Rental overdue|orderId = rental;userId = 44;hours = 2|OrderResponse (new deadline, amount to pay): overdue hours charged first
OrderServiceBoxIncidentTest#extendingARentalIsRefusedWhileTheBoxIsBeingFixed|A|Box incident open|orderId = 96;userId = 44;hours = 2|Rental not extended|ORDER_BOX_INCIDENT_OPEN
""")

F("UC10 Rent Locker by Hours", "Figure 3.8.4: End Rental at the Kiosk", "IotService / OrderService", "end-rental-with-code / pickupStorage(orderId, userId)",
  "The renter reopens the box with the PIN, takes the items and ends the rental; the box is released.",
  "RENTAL order STORING", """
IotServiceTest#endRentalWithCodeReleasesRentalAfterRecentOpen|N|Box opened recently|request.lockerId = 7;request.code = rental PIN|pickupStorage(orderId): OrderResponse COMPLETED, box released
IotServiceTest#endRentalWithCodeRejectsNonRentalOrder|A|SEND order|request.lockerId = 7;request.code = send PIN|Rental not ended|ORDER_TYPE_INVALID
OrderServiceRentalPaymentTest#pickupStorageRejectsRentalWhenExtensionBalanceIsStillUnpaid|A|Extension not paid|orderId = rental;userId = 44|Rental not ended|ORDER_UNPAID
""")

# ============================================================== 3.9 Reset PIN and Send Pickup Code to Receiver
F("UC08 Send Parcel via Locker", "Figure 3.9.2: Reset PIN", "OrderService", "resetPin(orderId, userId)",
  "The owner gets a new PIN; the old one stops working. A stored parcel's new code is e-mailed to the receiver.",
  "Order of the customer", """
OrderServiceBenefitsTest#resetPinOnlyWhileOrderStillUsesItsPin|N|Order STORING with PIN / COMPLETED without PIN|orderId = 21;userId = 44|OrderResponse: new PIN (STORING)|ORDER_STATUS_INVALID
OrderServiceBenefitsTest#resettingPinOfStoredParcelEmailsTheNewPinToTheReceiver|N|Order STORING;Receiver e-mail set|orderId = 21;userId = 44|OrderResponse: new PIN;notifyGuest(receiver e-mail: new code, pickup deadline)
OrderServiceBenefitsTest#resettingTheDropPinDoesNotEmailTheReceiver|B|Order INITIALIZED;Receiver e-mail set|orderId = 21;userId = 44|OrderResponse: new drop PIN, receiver not e-mailed
""")

F("UC08 Send Parcel via Locker", "Figure 3.9.3: Send Pickup Code to Receiver", "OrderService", "sendReceiverEmail(orderId, userId, email)",
  "The sender sends the pickup code (or the coming-parcel notice) to the receiver's e-mail, at most once per minute.",
  "SEND order of the customer", """
OrderServiceBenefitsTest#senderResendsPickupCodeToReceiverEmailOncePerMinute|N|Order STORING;Receiver e-mail set|orderId = 21;userId = 44;email = null, then again within 1 min|ReceiverOrderEmailResponse(maskedEmail, includesPickupCode = true, sentAt)|RECEIVER_EMAIL_TOO_SOON
OrderServiceBenefitsTest#beforeDropResendSendsOrderInfoWithoutTheDropPin|N|Order INITIALIZED, PAID|orderId = 21;userId = 44;email = null|ReceiverOrderEmailResponse: includesPickupCode = false (coming-parcel notice)
OrderServiceBenefitsTest#unpaidResendOnlySavesTheReceiverEmail|B|Order INITIALIZED, UNPAID|orderId = 21;userId = 44;email = ' moi@example.com '|saved only (sentAt = null)
OrderServiceBenefitsTest#oldOrderWithoutEmailAsksForOne|A|Order STORING without receiver e-mail|orderId = 21;userId = 44;email = null|Nothing sent|RECEIVER_EMAIL_MISSING
OrderServiceBenefitsTest#onlyTheSenderCanResendTheReceiverEmail|A|Order STORING|orderId = 21;userId = 99 (not the sender);email = null|Nothing sent|Exception: caller is not the sender
""")

# ============================================================== 3.10 Rate Order, Complaint and Feedback Handling
F("UC12 Manage My Orders", "Figure 3.10.2: Rate an Order / Figure 3.10.3: Administrator Replies to Feedback", "OrderService / AdminFeedbackService",
  "rate(orderId, request, userId) / reply(id, text, adminId)",
  "The owner rates a completed order; the administrator replies and the customer is notified.",
  "Order COMPLETED", """
OrderServiceRatingReplyTest#editingTheRatingKeepsTheEarlierReply|N|Rating already replied by the admin|orderId = 261;request.rating = 5;userId = 30 (owner)|OrderRatingResponse: new stars, earlier admin reply kept
AdminFeedbackJpaTest#replyIsStoredAndTheCustomerIsNotifiedEvenIfNotifyingFails|A|notification-service down|id = rating id;text = ' Xin lỗi, đã vệ sinh ô ';adminId = 99|FeedbackDetail: adminReply saved (trimmed)
""")

# ============================================================== 3.11 Refund Requests
F("UC21 Process Refunds", "Figure 3.11.2: Request and Approve a Refund", "PaymentService",
  "requestRefund(userId, request) / adminApproveRefund(id, adminId, request)",
  "The order owner asks for a refund within the policy; the administrator approves it after the bank transfer.",
  "Paid order exists", """
PaymentServiceAccessTest#refundRequestForSomeoneElsesOrderIsForbidden|A|Order of another customer|userId = stranger;request.orderId = 55|No refund saved, order status unchanged|ORDER_FORBIDDEN
PaymentServiceAccessTest#ownerRefundRequestPassesOwnershipCheck|A|Order not paid|userId = owner;request.orderId = 55|Ownership check passed, stopped at the payment check|ORDER_NOT_PAID
PaymentServiceMoneyRulesTest#customerCannotAskForMoreThanTheOrderPaid|B|Order paid 15,000|userId = owner;request.amount = 20,000|No refund saved|REFUND_AMOUNT_EXCEEDS_PAID
PaymentServiceMoneyRulesTest#refundStatusOfTheOrderFollowsHowMuchWasRefunded|N|Refunds approved / rejected|id = refund id;adminId = 1;request.transferRef = bank reference|RefundResponse;updatePaymentStatus(orderId, REFUNDED / REFUND_PENDING)
PaymentServiceMoneyRulesTest#approvingAPartialRefundKeepsTheOrderPaidAndReportsTheRefundedAmount|B|Partial refund|id = refund id;adminId = 1;request.transferRef = bank reference|RefundResponse;updatePaymentStatus(orderId, PAID) with refunded amount
PaymentServiceMoneyRulesTest#approvingACompensationPayoutReportsItPaidToTheIncident|N|Compensation payout PENDING|id = payout id;adminId = 1;request.transferRef = bank reference|RefundResponse;Incident told the payout is paid
""")

# ============================================================== 3.12 Promotions, Vouchers and Loyalty Points
F("UC14 Manage Vouchers", "Figure 3.12.2: Exchange Points for a Voucher", "VoucherExchangeService", "exchange(promotionId, userId)",
  "Exchange loyalty points for a voucher with a point price; nothing is saved when the points cannot be spent.",
  "Promotion with a point price", """
VoucherExchangeServiceTest#exchangeSpendsPointsAndSavesVoucher|N|Enough points|promotionId = DOI10K;userId = 44|VoucherExchangeResult: points spent, voucher SAVED
VoucherExchangeServiceTest#usedVoucherCanBeExchangedAgain|N|Voucher already used|promotionId = DOI10K;userId = 44|VoucherExchangeResult: voucher SAVED again
VoucherExchangeServiceTest#notEnoughPointsSavesNothing|A|Points < price|promotionId = DOI10K;userId = 44|Nothing saved|LOYALTY_POINTS_INSUFFICIENT
VoucherExchangeServiceTest#heldVoucherCannotBeExchangedAgainUntilUsed|A|Voucher still held|promotionId = DOI10K;userId = 44|Nothing saved|VOUCHER_ALREADY_HELD
VoucherExchangeServiceTest#ordinaryPromotionIsNotExchangeable|A|Promotion without point price|promotionId = ordinary promotion;userId = 44|Nothing saved|PROMOTION_NOT_EXCHANGEABLE
VoucherExchangeServiceTest#loyaltyFailureRefundsAndSavesNothing|A|loyalty-service fails|promotionId = DOI10K;userId = 44|refundVoucherExchange(reference), nothing saved|LOYALTY_UNAVAILABLE
""")

F("UC14 Manage Vouchers", "Figure 3.12.2: Exchange Points for a Voucher", "LoyaltyService", "exchangeForVoucher(request)",
  "Deduct the point price once per exchange reference without lowering the member tier.",
  "Loyalty account of user 7", """
LoyaltyVoucherExchangeTest#exchangeDeductsPointsWithoutLoweringTier|N|Balance 200,000 points|request.userId = 7;request.pointsCost = 10,000;request.reference = 'VX-1'|new balance 190,000, tier unchanged
LoyaltyVoucherExchangeTest#notEnoughPointsExchangesNothing|A|Balance 9,999 points|request.userId = 7;request.pointsCost = 10,000;request.reference = 'VX-2'|exchanged = false, balance 9,999|LOYALTY_POINTS_INSUFFICIENT
LoyaltyVoucherExchangeTest#sameReferenceIsDeductedOnce|B|Reference VX-3 already deducted|request.userId = 7;request.pointsCost = 10,000;request.reference = 'VX-3'|Deducted once only
LoyaltyVoucherExchangeTest#refundGivesPointsBackOnce|B|Exchange VX-4 done|request.reference = 'VX-4' (refund)|Points given back once
""")

F("UC12 Manage My Orders", "Figure 3.12.3: Earn Points when an Order Completes", "LoyaltyService", "awardOrderPoints(userId, orderId, paid)",
  "When an order completes, the customer earns 10 % of the paid amount once per order.",
  "order.completed event received", """
OrderCompletedPointsListenerTest#paidOrderEarnsOnPaidAmount|N|Order PAID 25,000|userId = 44;orderId = 55;paid = 25,000|awardOrderPoints called with the paid amount
LoyaltyOrderPointsTest#completedOrderEarnsTenPercentAsPoints|N|Order COMPLETED, paid 50,000|userId = 44;orderId = 55;paid = 50,000|LoyaltyAccountResponse: +5,000 points
LoyaltyOrderPointsTest#earnRateFollowsAdminSetting|N|Earn rate changed by the admin|userId = 44;orderId = 55;paid = 50,000|LoyaltyAccountResponse: points by the new rate
LoyaltyOrderPointsTest#freeOrTinyOrdersEarnNothing|B||userId = 44;orderId = 55;paid = 0 / very small|0 points
LoyaltyOrderPointsTest#orderAlreadyRewardedIsNotRewardedAgain|B|Order already rewarded|userId = 44;orderId = 55;paid = 50,000|Optional.empty (idempotent)
OrderCompletedPointsListenerTest#unpaidFreeOrRefundedOrdersEarnNothing|B|Order UNPAID / REFUND_PENDING|userId = 44;orderId = 55;paid = 25,000|awardOrderPoints not called
OrderCompletedPointsListenerTest#redeliveredEventHittingUniqueIndexIsIgnored|A|Event delivered twice|userId = 44;orderId = 55;paid = 25,000|Duplicate ignored (unique index)
OrderCompletedPointsListenerTest#otherEventsAreIgnored|A||event = order.status.changed / null|awardOrderPoints not called
""")

# ============================================================== 3.13 Drone Delivery Booking
F("UC11 Book Drone Delivery", "Figure 3.13.2: Book a Drone Delivery", "DroneOrderBookingService", "create(request, userId, key)",
  "Book a drone delivery: pick the launch locker, check weight, weather and the receive box, apply vouchers / points.",
  "Customer signed in;Lockers with landing pad", """
DroneHomePickupFlowPostgresTest#quoteAndBookingPickTheLockerNearestToTheSender|N|Several launch lockers|request.pickupLocation = sender's point;userId = sender;key = new key|DroneDeliveryOrderResponse: nearest locker, DRONE box RESERVED
DroneHomePickupFlowPostgresTest#bookingFallsBackToTheNextLockerWhenTheNearestCannotServe|A|Nearest locker FAULT / MAINTENANCE|request.pickupLocation = sender's point;userId = sender;key = new key|DroneDeliveryOrderResponse: next locker used
DroneHomePickupFlowPostgresTest#bookingEnforcesRequiredFieldsRangeAndWeightLimit|B||request = no address / weight over the limit / out of range;userId = sender;key = new key|No order created|BusinessException DRONE_PAYLOAD_TOO_HEAVY
DroneHomePickupFlowPostgresTest#sameIdempotencyKeyReturnsTheSameOrderWithoutReservingAgain|B|Order booked with key K|request = same request;userId = sender;key = K|existing order (no duplicate), no new reservation
DroneHomePickupFlowPostgresTest#bookingRejectsAReceiveBoxThatBelongsToAnotherLocker|A||request.destinationBoxId = box of another locker;userId = sender;key = new key|No order created|DRONE_DESTINATION_CELL_LOCKER_MISMATCH
DroneOrderBookingBenefitsTest#rejectsDestinationCellAlreadyHeldByActiveOrder|A|Receive box held by an active order|request.destinationBoxId = 9001;userId = 44;key = new key|No order created|BusinessException
DroneOrderBookingBenefitsTest#unsafeWeatherBlocksBookingBeforeDestinationCellIsReserved|A|assessJourney = unsafe (rain in 30 min)|request = valid booking;userId = 44;key = new key|Receive box not reserved|BusinessException
DroneOrderBookingBenefitsTest#voucherIsCheckedAtTheSourceLockerThenPointsThenFreeCheck|N|Voucher TUTV of the source locker|request.voucherCode = ' tutv ';request.points = 40;userId = 44;key = 'idem-1'|DroneDeliveryOrderResponse: applyVouchers / redeemPoints at the source locker
DroneOrderBookingBenefitsTest#fullyDiscountedDroneOrderTellsTheSenderNoPaymentIsNeeded|B|Voucher covers the whole fee|request.voucherCode = 'FREE';userId = 44;key = 'idem-2'|DroneDeliveryOrderResponse: paid, sender told no payment is needed
DroneOrderBookingBenefitsTest#invalidVoucherReleasesTheReservedCell|A|Voucher of another locker|request.voucherCode = 'TUTV';userId = 44;key = new key|Reserved box released|PROMOTION_INVALID
DroneOrderBookingBenefitsTest#linksReceiverAccountByRegisteredEmail|N|Receiver e-mail has an account|request.receiverEmail = 'nhan@gmail.com';userId = 44;key = new key|DroneDeliveryOrderResponse: receiver account linked
""")

F("UC11 Book Drone Delivery", "Figure 3.13.2: Book a Drone Delivery / Figure 3.16.3: Launch the Drone", "DroneWeatherService",
  "assessJourney(source, destination) / assessRoute(source, destination)",
  "Check the forecast along the flight route (Open-Meteo, MET Norway as fallback) with the admin weather rules.",
  "Weather providers mocked", """
DroneWeatherServiceTest#journeyStartsAtTheSendersPickupPointAndRainThereBlocksTheOrder|N|Rain at the pickup point|source = sender's pickup point;destination = receiver locker|unsafe
DroneWeatherServiceTest#reportsUnsafeWhenRainIsForecastAtAnIntermediateRoutePoint|N|Rain at a middle route point|source = launch locker;destination = receiver locker|unsafe
DroneWeatherServiceTest#metNorwayRainShowersMakeTheRouteUnsafe|N|Open-Meteo down;MET Norway rain showers|source = launch locker;destination = receiver locker|unsafe (provider MET Norway)
DroneWeatherServiceTest#fallsBackToMetNorwayWhenOpenMeteoFailsAndReportsTheProvider|A|Open-Meteo down|source = launch locker;destination = receiver locker|safe / unsafe from MET Norway
DroneWeatherServiceTest#bothProvidersDownMeansUnavailableAndIsNotCached|A|Both providers down|source = launch locker;destination = receiver locker|UNAVAILABLE, not cached
DroneWeatherServiceTest#adminWeatherRulesApplyWithoutRestart|N|Admin changed the weather rules|source = launch locker;destination = receiver locker|New rules applied
DroneWeatherServiceTest#missingForecastOnlyBlocksWhenAdminRequiresIt|B|Forecast missing|source = launch locker;destination = receiver locker|unsafe only when the admin requires a forecast
DroneWeatherServiceTest#weatherCheckOffKeepsTheRealForecastButNeverBlocks|B|Weather check off|source = launch locker;destination = receiver locker|safe, real forecast kept
DroneWeatherServiceTest#acceptsOpenMeteoUtcTimestampsWithoutOffset|B||forecast time = UTC without offset|Parsed correctly
""")

# ============================================================== 3.14 Pickup Address Lookup
F("UC11 Book Drone Delivery", "Figure 3.14.2: Look Up the Address of the Pickup Point", "DroneGeocodingService", "reverse(latitude, longitude)",
  "Find the address of the pinned pickup point through Photon, then Nominatim; answers are cached 24 h.",
  "Geocoding services mocked", """
DroneGeocodingServiceTest#reverseUsesPhotonAndRemembersTheAnswer|N|Point in Vietnam|latitude = 10.84;longitude = 106.80 (called twice)|address from Photon;second call: address (cached)
DroneGeocodingServiceTest#reverseFallsBackToNominatimWhenPhotonFails|A|Photon fails|latitude = 10.84;longitude = 106.80|address from Nominatim
DroneGeocodingServiceTest#reverseIsEmptyWhenBothSourcesFailAndRetriesNextTime|A|Photon and Nominatim fail|latitude = 10.84;longitude = 106.80 (called twice)|still not found, not cached
DroneGeocodingServiceTest#pointsOutsideVietnamAreIgnored|B||latitude / longitude outside Vietnam|still not found
DroneGeocodingServiceTest#invalidPointIsRejected|A||latitude = 200;longitude = 106.80||BusinessException
""")

# ============================================================== 3.15 Drone Home Pickup
F("UC32 Process Drone Order", "Figure 3.15.2: Offer, Accept and Confirm a Home Pickup", "DronePickupService",
  "startForPaidOrder(orderId) / accept(orderId, technicianId) / confirmPickedUp(orderId, techId, code, matched, note, photo)",
  "After payment the nearest drone technician on duty is offered the home pickup; the technician accepts and confirms it.",
  "Drone order with home pickup", """
DroneHomePickupFlowPostgresTest#paymentOffersThePickupToTheNearestIdleTechnicianOnDuty|N|Order paid;2 technicians on duty|orderId = paid order|requestNotification(technician, new pickup) to the nearest idle one
DroneHomePickupFlowPostgresTest#decliningOrIgnoringAnOfferPassesItToTheNextNearestTechnician|N|Offer pending|orderId = paid order;technicianId = nearest (declines / no answer)|Offer passed to the next nearest technician
DroneHomePickupFlowPostgresTest#aBusyTechnicianIsSkippedAndAnOrderWaitsWhenNobodyIsFree|A|All technicians busy|orderId = paid order|Order waits, no offer
DroneHomePickupFlowPostgresTest#staleLocationIsOnlyAFallbackAndOffDutyIsNeverOffered|B|Stale location / off duty|orderId = paid order|Off-duty technician never offered
DronePickupServiceTest#offerPendingNeverInvitesATechnicianBeyondThePickupRadius|B|Technician outside the pickup radius|orderId = paid order|Technician not invited
DroneHomePickupFlowPostgresTest#missedPaymentHookIsRepairedByTheDispatchSweep|A|Payment hook missed|orderId = paid order (dispatch sweep)|Offer created by the sweep
DroneHomePickupFlowPostgresTest#acceptedTechnicianCannotGoOffDutyAndIsReplacedWhenTheyNeverShowUp|A|Pickup accepted|orderId = paid order;technicianId = accepted technician (ends shift / no show)|Technician replaced when not showing up|DRONE_TECHNICIAN_HAS_ACTIVE_PICKUP
DroneHomePickupFlowPostgresTest#adminAssignsATechnicianByHand|N|Caller ADMIN|orderId = paid order;technicianId = chosen technician|notify customer: technician on the way
DroneHomePickupFlowPostgresTest#heavierParcelAtHomeIsPaidByQrThenTheStationWeighsAgainstIt|B|Pickup accepted;Parcel heavier than declared|orderId = paid order;techId = TECH_NEAR;code = pickup code;matched = false;photo = parcel photo|Weight surcharge paid by QR, station weighs against it
DroneHomePickupFlowPostgresTest#senderDecliningTheHomeSurchargeClosesTheOrderAndRefundsEverything|A|Pickup accepted;Parcel still heavier|orderId = paid order;techId = TECH_NEAR;matched = false|Order closed, everything refunded
DroneHomePickupFlowPostgresTest#senderMayCancelUntilTheParcelIsPickedUpAndTheTechnicianIsFreed|B|Before / after confirmPickedUp|orderId = paid order (cancel by sender)|CANCELED and technician freed before pickup|DRONE_ORDER_STATUS_INVALID
""")

# ============================================================== 3.16 Drone Dispatch, Loading and Launch
F("UC32 Process Drone Order", "Figure 3.16.2: Accept Drone Order and Confirm Loading", "DroneOrderMaintenanceService", "accept(orderId, userId, role, request)",
  "The drone technician accepts a paid order with a drone that passes the preflight checks; the drone is RESERVED.",
  "Drone order AWAITING_DISPATCH, paid", """
DroneOrderMaintenanceServiceTest#acceptCreatesAwaitingLoadingMissionWhenPreflightPasses|N|Drone ACTIVE, battery known;Parcel in the source box|orderId = 21;userId = drone technician;role = DRONE_TECHNICIAN;request.droneId = idle drone|Mission AWAITING_LOADING;transitionDroneStatus(drone, RESERVED);notifyDeliveryStatus(ACCEPTED)
DroneOrderMaintenanceServiceTest#acceptReturnsExistingMissionForSameIdempotencyKey|B|Order already accepted with key K|orderId = 21;userId = drone technician;role = DRONE_TECHNICIAN;request.idempotencyKey = K|Existing mission returned, nothing reserved again
DroneOrderMaintenanceServiceTest#acceptIsRejectedUntilTheSenderConfirmsTheParcelIsInTheSourceCell|A|Parcel not dropped in the source box|orderId = 21;userId = drone technician;role = DRONE_TECHNICIAN;request.droneId = idle drone|Order not accepted|DRONE_PARCEL_NOT_DROPPED
DroneOrderMaintenanceServiceTest#acceptIsRejectedWhenTheDroneBatteryIsUnknown|A|Drone battery unknown|orderId = 21;userId = drone technician;role = DRONE_TECHNICIAN;request.droneId = drone without battery|Order not accepted|DRONE_BATTERY_UNKNOWN (preflight error)
DroneOrderMaintenanceServiceTest#acceptAndLaunchAreRejectedWhileFlightsAreSuspended|A|Flights suspended by the admin|orderId = 21;userId = drone technician;role = DRONE_TECHNICIAN|Order not accepted, not launched|DRONE_FLIGHTS_SUSPENDED
""")

F("UC32 Process Drone Order", "Figure 3.16.2: Accept Drone Order and Confirm Loading", "DroneOrderMaintenanceService", "confirmLoading(orderId, userId, role, request)",
  "The assigned technician confirms weight, seal code and checklist; a heavier parcel is charged the fee difference.",
  "Mission AWAITING_LOADING", """
DroneOrderMaintenanceServiceTest#confirmLoadingRecordsAuditAndMakesMissionReadyToLaunch|N|Assigned technician|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN;request = weight, seal code, checklist|Mission READY_TO_LAUNCH;notifyDeliveryStatus(LOADED)
DroneOrderMaintenanceServiceTest#confirmLoadingGeneratesSealCodeWhenNoneIsSent|N|Assigned technician|orderId = 21;userId = assigned technician;request.sealCode = empty|generateSealCode(): seal code created
DroneOrderMaintenanceServiceTest#confirmLoadingChargesTheDifferenceWhenParcelIsHeavierThanDeclared|N|Declared weight lower than measured|orderId = 21;userId = assigned technician;request.weight = heavier than declared|applyWeightSurcharge(): payment UNPAID for the difference (+ surcharge request)
DroneOrderMaintenanceServiceTest#weightSurchargeIsTheBaseFeeDifferenceNotReducedByVoucherOrPoints|B|Fee 15,000 with voucher 3,000 and points 2,000|orderId = 21;userId = assigned technician;request.weight = heavier|Surcharge = base fee difference only
DroneOrderMaintenanceServiceTest#confirmLoadingDoesNotChargeWithinScaleToleranceOrWhenLighter|B||orderId = 21;userId = assigned technician;request.weight = within tolerance / lighter|No surcharge
DroneOrderMaintenanceServiceTest#reloadingAfterADroneSwapDoesNotChargeTheSurchargeTwice|B|Surcharge already paid, drone swapped|orderId = 21;userId = assigned technician;request.weight = same weight|Surcharge not charged twice
DroneOrderMaintenanceServiceTest#stationWeightWithinToleranceOfHomeWeightNeedsNoApprovalAndNoSurcharge|B|Weighed 1,180 g at home|orderId = 21;userId = assigned technician;request.weight = within tolerance of the home weight|Mission READY_TO_LAUNCH, no approval needed
DroneOrderMaintenanceServiceTest#stationWeightMismatchBlocksLaunchUntilAnAdminApproves|A|Weighed 1,000 g at home|orderId = 21;userId = assigned technician;request.weight = far from the home weight|Launch blocked until an admin approves|DRONE_WEIGHT_MISMATCH_PENDING
DroneOrderMaintenanceServiceTest#reloadingClearsAnEarlierApproval|B|Weight mismatch approved before|orderId = 21;userId = assigned technician;request = new loading|Earlier approval cleared
DroneOrderMaintenanceServiceTest#confirmLoadingRejectsPayloadAboveConfiguredLimit|A|Payload limit set by the admin|orderId = 21;userId = assigned technician;request.weight = above the limit|Mission unchanged|DRONE_PAYLOAD_TOO_HEAVY
DroneOrderMaintenanceServiceTest#confirmLoadingRejectsAnotherDroneTechnician|A|Mission of another technician|orderId = 21;userId = other drone technician;role = DRONE_TECHNICIAN|Mission unchanged|DRONE_MISSION_NOT_ASSIGNED_TO_USER
""")

F("UC32 Process Drone Order", "Figure 3.16.3: Launch the Drone", "DroneOrderMaintenanceService", "launch(orderId, userId, role)",
  "Launch the loaded mission when the route weather is safe; the drone goes IN_FLIGHT and the receiver is e-mailed.",
  "Mission READY_TO_LAUNCH", """
DroneOrderMaintenanceServiceTest#launchMarksMissionLaunchingAndRequestsDroneStateChange|N|Loading confirmed;Weather safe|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Mission LAUNCHING;transitionDroneStatus(drone, IN_FLIGHT)
DroneOrderMaintenanceServiceTest#launchSkipsTheWeatherCheckWhileAdminHasTurnedItOff|B|Weather check off;Forecast UNSAFE|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Mission LAUNCHING (weather not checked)
DroneOrderMaintenanceServiceTest#launchIsBlockedWhenTheLatestRouteForecastIsUnsafe|A|assessRoute = UNSAFE|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Drone not launched|DRONE_WEATHER_UNSAFE (weather blocked)
DroneOrderMaintenanceServiceTest#launchRejectsReadyMissionWithoutLoadingAudit|A|Loading not confirmed|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Drone not launched|DRONE_LOADING_NOT_CONFIRMED
DroneOrderMaintenanceServiceTest#launchRejectsMissionWhenReservationWasLost|A|Drone reservation lost|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Drone not launched|DRONE_RESERVATION_LOST
DroneOrderMaintenanceServiceTest#launchRejectsMissionWhileWeightSurchargeIsUnpaid|A|Weight surcharge UNPAID|orderId = 21;userId = assigned technician;role = DRONE_TECHNICIAN|Drone not launched|DRONE_SURCHARGE_UNPAID
""")

# ============================================================== 3.17 Drone Flight Tracking and Stage Progress
F("UC32 Process Drone Order", "Figure 3.17.2: Advance Flight Stage and Live Position", "DroneMissionProgressService", "advanceByOperator(orderId, userId, expected)",
  "The launching technician moves a STANDARD mission one stage forward; DEMO missions move automatically.",
  "Drone order in flight", """
DroneMissionProgressServiceTest#operatorAdvancesStandardMissionOneStageAndRecordsWhoDidIt|N|STANDARD mission LAUNCHING|orderId = 21;userId = 99 (operator);expected = LAUNCHING|advance(order, mission, actor, stage): DEPARTED, actor recorded
DroneMissionProgressServiceTest#advanceWithMatchingExpectedStageMovesOneStage|N|STANDARD mission EN_ROUTE|orderId = 21;userId = 99;expected = EN_ROUTE|advance(...): APPROACHING
DroneMissionProgressServiceTest#operatorConfirmingDepositFinishesTheDelivery|N|STANDARD mission ARRIVED|orderId = 21;userId = 99;expected = ARRIVED|Mission DEPOSITED, order READY_FOR_PICKUP, box STORING
DroneMissionProgressServiceTest#depositEmailsThePickupCodeToTheReceiverAndLogsWhenItWasSent|N|Mission ARRIVED;Receiver has an account|orderId = 21;userId = 99;expected = ARRIVED|notifyDeliveryStatus(stage): pickup code e-mailed, sent time logged
DroneMissionProgressServiceTest#failedDeliveryOfTheCodeIsLoggedSoTheSenderKnowsToShareIt|A|Receiver without account|orderId = 21;userId = 99;expected = ARRIVED|Failed code delivery logged for the sender
DroneMissionProgressServiceTest#advanceIsRefusedWhenTelemetryAlreadyMovedTheStage|A|Telemetry moved the mission to APPROACHING|orderId = 21;userId = 99;expected = EN_ROUTE|Stage unchanged|DRONE_STAGE_CHANGED
DroneMissionProgressServiceTest#onlyTheAssignedOperatorMayAdvance|A|Mission of operator 99|orderId = 21;userId = another technician;expected = EN_ROUTE|Stage unchanged|DRONE_MISSION_NOT_ASSIGNED_TO_USER
DroneMissionProgressServiceTest#demoMissionCannotBeAdvancedByHand|B|DEMO mission EN_ROUTE|orderId = 21;userId = 99;expected = EN_ROUTE|Stage unchanged|DRONE_STAGE_AUTOMATED
DroneMissionProgressServiceTest#missionThatHasNotLaunchedCannotBeAdvanced|B|Mission READY_TO_LAUNCH|orderId = 21;userId = 99;expected = READY_TO_LAUNCH|Stage unchanged|DRONE_MISSION_STATUS_INVALID
""")

# ============================================================== 3.18 Drone Return to Station
F("UC37 Confirm Drone Return to Station", "Figure 3.18.2: Parcel in the Box: Drone Starts Flying Back", "DroneReturnFlightService", "start(order, mission)",
  "When the parcel is in the receiving box the drone flies back home as RETURNING and takes no new order.",
  "Mission DEPOSITED", """
DroneReturnFlightServiceTest#parcelInLockerStartsReturnFlightToHomeStationAndTellsTechnician|N|Drone IN_FLIGHT|order = drone order 21;mission = deposited mission|drone RETURNING (cannot take a new order);requestNotification(technician who launched, 'Drone flying back')
DroneReturnFlightServiceTest#startStillRecordsReturnWhenLockerServiceIsDown|A|locker-service not reachable|order = drone order 21;mission = deposited mission|keep RETURNING on the mission; the sweep retries the change
DroneReturnFlightServiceTest#startIsIdempotent|B|Return already started|order = drone order 21;mission = returning mission|Nothing changed the second time
""")

F("UC37 Confirm Drone Return to Station", "Figure 3.18.3: Technician Confirms the Drone Is Back", "DroneReturnFlightService", "confirmByTechnician(orderId, userId, batteryPercent, note)",
  "The technician who launched the drone confirms it is back with the battery level; the drone becomes IDLE or CHARGING.",
  "Return leg RETURNING", """
DroneReturnFlightServiceTest#technicianConfirmsWithBatteryAndDroneBecomesIdle|N|Launched by this technician|orderId = 21;userId = launching technician;batteryPercent = 80;note = 'Đã về trạm'|drone IDLE, return RETURNED (by TECHNICIAN)
DroneReturnFlightServiceTest#lowBatteryOnReturnSendsDroneToCharging|B|Pre-flight minimum battery 20 %|orderId = 21;userId = launching technician;batteryPercent = at or below the minimum|drone CHARGING
DroneReturnFlightServiceTest#adminConfirmsOnBehalfAndTechnicianIsNotified|N|Caller ADMIN|orderId = 21;userId = admin;batteryPercent = 80|Return confirmed, technician notified
DroneReturnFlightServiceTest#confirmationAcceptsDroneAlreadyMovedElsewhere|B|Drone already moved by another flow|orderId = 21;userId = launching technician;batteryPercent = 80|Return RETURNED, drone status kept
DroneReturnFlightServiceTest#onlyTheLaunchingTechnicianCanConfirm|A|Launched by another technician|orderId = 21;userId = other technician;batteryPercent = 80|Return unchanged|DRONE_MISSION_NOT_ASSIGNED_TO_USER (403)
DroneReturnFlightServiceTest#batteryIsRequired|A||orderId = 21;userId = launching technician;batteryPercent = null|Return unchanged|DRONE_RETURN_BATTERY_REQUIRED
DroneReturnFlightServiceTest#secondConfirmationIsRejected|A|Return already confirmed|orderId = 21;userId = launching technician;batteryPercent = 80|Return unchanged|DRONE_RETURN_NOT_PENDING (409)
DroneReturnFlightServiceTest#confirmationFailsWhenDroneStatusCannotBeUpdated|A|locker-service refuses the status change|orderId = 21;userId = launching technician;batteryPercent = 80|Return stays RETURNING|DRONE_STATUS_SYNC_FAILED
""")

F("UC37 Confirm Drone Return to Station", "Figure 3.18.4: Return Overdue: Drone Marked Faulty", "DroneReturnFlightService", "sweep (every 30 s)",
  "Every 30 s the open return legs are checked: missed changes retried, telemetry landings confirmed, overdue drones set FAULT.",
  "Return legs RETURNING", """
DroneReturnFlightServiceTest#overdueReturnFaultsDroneWithIncidentAndAlerts|N|Elapsed >= drone-return-timeout-minutes|legs = one RETURNING leg past the timeout|transitionDroneStatus(id, RETURNING -> FAULT, reason);drone FAULT + incident ticket;requestNotification(technician + administrators, 'Drone not back at station')
DroneReturnFlightServiceTest#notOverdueBeforeTimeoutAndNeverWhenTimeoutDisabled|B|Before the timeout / timeout off|legs = one RETURNING leg|Leg stays RETURNING
DroneReturnFlightServiceTest#lateConfirmationAfterOverdueKeepsDroneFaulted|B|Drone already FAULT (overdue)|legs = leg confirmed late|Drone stays FAULT
DroneReturnFlightServiceTest#sweepRetriesMissedSwitchToReturning|A|Drone still IN_FLIGHT (missed change)|legs = one RETURNING leg|transitionDroneStatus(id, IN_FLIGHT -> RETURNING)
DroneReturnFlightServiceTest#sweepClosesReturnWhenDroneWasMovedElsewhere|B|Drone changed elsewhere (MAINTENANCE)|legs = one RETURNING leg|Leg CLOSED
DroneReturnFlightServiceTest#demoOrderWithoutPiReturnsBySimulatorAfterThreeStages|N|DEMO order without telemetry|legs = leg after 3 stages|Return RETURNED by SIMULATOR
DroneReturnFlightServiceTest#telemetryLandingAtStationConfirmsReturn|N|Telemetry: landed at the station|legs = one RETURNING leg|Return RETURNED by TELEMETRY
DroneReturnFlightServiceTest#telemetryLandingFarFromStationIsIgnored|A|Telemetry: landed far from the station|legs = one RETURNING leg|Leg stays RETURNING
""")

# ============================================================== 3.19 Drone Parcel Drop Incident
F("UC34 Report Parcel Drop", "Figure 3.19.2: Report a Dropped Parcel / Figure 3.19.3: Recovery, Proposal and Customer Decision", "DroneParcelIncidentService",
  "report(...) / submitRecovery(...) / propose(...) / customerRespond(...)",
  "Record a dropped parcel, the recovery result, the admin's proposal and the sender's decision.",
  "Drone order in flight", """
DroneParcelIncidentServiceTest#dropIsRecordedEvenWhenLockerTicketsCannotBeCreated|A|createIncidentTickets fails|orderId = drone order;userId = drone technician;role = DRONE_TECHNICIAN;key = new key;request = drop report|Incident DROP_REPORTED / INVESTIGATING recorded
DroneParcelIncidentServiceTest#idempotencyKeyCannotBeReusedForAnotherOrder|A|Key used for another order|orderId = other order;key = reused key|No incident created|IDEMPOTENCY_KEY_REUSED
DroneParcelIncidentServiceTest#recoverySubmissionRequiresRealPhotoEvidence|A|Recovery SEARCHING|id = incident;userId = recovery technician;request = result INTACT without photo|Recovery not submitted|RECOVERY_EVIDENCE_REQUIRED
DroneParcelIncidentServiceTest#proposalIsEmailedToTheSender|N|Incident VERIFIED|id = incident;adminId = 1;request = COMPENSATION_ONLY (minor damage)|notify proposal: e-mail to the sender
DroneParcelIncidentServiceTest#newProposalSupersedesTheDisputedOne|N|Proposal DISPUTED|id = incident;adminId = 1;request = new COMPENSATION_ONLY|Old proposal SUPERSEDED, incident AWAITING_CUSTOMER_RESPONSE
DroneParcelIncidentServiceTest#proposalIsRejectedOnceTheIncidentIsSettledOrAwaitingTheCustomer|A|Incident CLOSED / AWAITING_CUSTOMER_RESPONSE|id = incident;adminId = 1;request = COMPENSATION_ONLY|No proposal saved|INCIDENT_NOT_PROPOSABLE
DroneParcelIncidentServiceTest#badlyDamagedParcelCannotBeProposedForRedelivery|A|Parcel MAJOR_DAMAGE|id = incident;adminId = 1;request = FREE_REDELIVERY|No proposal saved|PARCEL_NOT_REDELIVERABLE
DroneParcelIncidentServiceTest#compensationUsesOrderPolicySnapshotAndRequiresReasonAboveSuggestedAmount|B|Suggested amount from the order policy|id = incident;adminId = 1;request.amount = above the suggestion without reason|No proposal saved|COMPENSATION_OVERRIDE_REASON_REQUIRED
DroneParcelIncidentServiceTest#customerReviewRequestPreservesProposalAndOpensDispute|N|Proposal AWAITING_CUSTOMER_RESPONSE|id = incident;userId = sender;request = REQUEST_REVIEW|Incident DISPUTED, proposal kept
DroneParcelIncidentServiceTest#receiverCannotAnswerTheProposalForTheSender|A|Proposal AWAITING_CUSTOMER_RESPONSE|id = incident;userId = receiver;request = ACCEPT|Proposal unchanged|INCIDENT_CUSTOMER_FORBIDDEN
DroneParcelIncidentServiceTest#acceptingAManualResolutionWithNothingLeftResolvesTheIncident|N|MANUAL_RESOLUTION proposal|id = incident;userId = sender;request = ACCEPT|Incident RESOLVED
""")

# ============================================================== 3.20 Locker Incident Ticket
F("UC13 Report Locker Incident", "Figure 3.20.2: Customer Reports a Box Fault", "OrderService", "reportBoxFault(orderId, userId, reason, attachments)",
  "The order owner reports a faulty box with photos; an order that has not started is cancelled automatically.",
  "Order of the customer with a box", """
OrderServiceBoxFaultTest#reportBoxFaultAutoCancelsInitializedUnpaidOrderAndKeepsBoxFaulted|N|Order INITIALIZED, UNPAID|orderId = 22;userId = owner;reason = 'Cửa kẹt';attachments = []|CellResponse: box FAULT;releaseBoxes + transition CANCELED (auto cancel)
OrderServiceBoxFaultTest#reportBoxFaultDoesNotAutoCancelPaidOrder|B|Order INITIALIZED, PAID|orderId = 23;userId = owner;reason = 'Cửa kẹt';attachments = []|CellResponse: box FAULT, order not cancelled
OrderServiceBoxFaultTest#reportBoxFaultForwardsFieldPhotosToLockerService|N|Order STORING (parcel inside)|orderId = 28;userId = owner;reason = 'Cửa kẹt';attachments = 2 field photos|markFault(boxId, reason, reporter, attachments) with the photos
OrderServiceBoxFaultTest#reportBoxFaultAllowsMissingReason|B|Order INITIALIZED, UNPAID|orderId = 27;userId = owner;reason = null;attachments = []|CellResponse: box FAULT, order CANCELED
OrderServiceBoxFaultTest#reportBoxFaultRejectsCompletedOrder|A|Order COMPLETED|orderId = 26;userId = owner;reason = 'Cửa kẹt'|No fault reported|ORDER_STATUS_INVALID
OrderServiceBoxFaultTest#reportBoxFaultRejectsNonOwner|A|Order of another customer|orderId = 24;userId = stranger;reason = 'Cửa kẹt'|No fault reported|ORDER_FORBIDDEN
""")

F("UC30 Handle Incident Ticket", "Figure 3.20.2: Customer Reports a Box Fault / Figure 3.20.3: Technician Claims and Resolves a Ticket", "LockerService",
  "markFault(boxId, reason, reporter, attachments) / claimReport(id, userId) / resolveReport(id, userId, request)",
  "Route the fault ticket to the locker's technician; the technician claims and resolves it and the box gets its earlier state back.",
  "Locker box exists", """
LockerServiceTicketRoutingTest#customerFaultIsRoutedToTheLockersTechnicianAndRemembersTheOrderHoldingTheBox|N|Box OCCUPIED;Locker technician assigned|boxId = box;reason = 'Cửa kẹt';reporter = CUSTOMER;attachments = []|CellResponse: box PENDING_CHECK;locker.report.routed (technician of the locker)
LockerServiceTicketRoutingTest#lockerWithoutTechnicianNotifiesEveryLockerTechnician|B|No technician assigned|boxId = box;reason = 'Cửa kẹt';reporter = CUSTOMER|Every LOCKER_TECHNICIAN notified
LockerServiceTicketRoutingTest#technicianReportIsSelfClaimedByRoleNotByName|N|Reporter is a locker technician|boxId = box;reason = 'Hỏng khoá';reporter = LOCKER_TECHNICIAN|Ticket IN_PROGRESS, claimed by the reporter
LockerServiceTicketRoutingTest#repeatedFaultOnABoxWithAnOpenTicketIsMergedIntoThatTicket|B|Box has an OPEN ticket|boxId = box;reason = new fault;reporter = CUSTOMER|Merged into the open ticket, no new ticket
LockerServiceTicketRoutingTest#claimReportRejectsTicketRoutedToAnotherTechnician|A|Ticket routed to technician TECH|id = 103;userId = another technician|Ticket not claimed|REPORT_ROUTED_TO_OTHER
LockerServiceTicketRoutingTest#openAndClosedReportsCannotSkipLifecycleStages|A|Ticket OPEN / RESOLVED|id = 55;userId = technician;request = resolve|Status unchanged|REPORT_NOT_IN_PROGRESS;REPORT_ALREADY_RESOLVED
LockerServiceTicketRoutingTest#onlyTheAssigneeResolvesAndATicketCannotBeResolvedTwice|A|Ticket IN_PROGRESS of TECH|id = 55;userId = other technician / TECH twice;request = resolve|Resolved once by the assignee|REPORT_NOT_ASSIGNED;REPORT_ALREADY_RESOLVED
LockerServiceTicketRoutingTest#resolvingReturnsTheBoxToWhatItWasBeforeTheFault|N|Box FAULT, was OCCUPIED|id = 55;userId = assignee;request = resolve|Box back to OCCUPIED;boxIncidentResolved(orderId)
LockerServiceTicketRoutingTest#adminResolveAlsoRestoresTheBoxUnlessAnotherTicketStillHoldsIt|B|Another ticket open on the box|id = 55;userId = admin;request = resolve|Box restored only when no other ticket holds it
LockerServiceTicketRoutingTest#closingTheLastBlockingTicketReopensTheLockerButNotAnAdminMaintenance|B|Locker MAINTENANCE by ticket / by admin|id = 60;userId = assignee;request = resolve|Locker ACTIVE again only for ticket maintenance
""")

F("UC30 Handle Incident Ticket", "Figure 3.20.3: Technician Claims and Resolves a Ticket", "ReportAttachmentService", "addByStaff(reportId, stage, attachments)",
  "The assigned technician adds field photos to a ticket in progress; the admin may add photos at any stage.",
  "Ticket exists", """
ReportAttachmentServiceTest#assignedTechnicianAddsInspectionPhotosWithLogNote|N|Ticket IN_PROGRESS;Caller is the assignee|reportId = ticket;stage = INSPECTION;attachments = photos of the caller|Photos saved, log note added
ReportAttachmentServiceTest#adminCanAddAnyStageRegardlessOfStatus|N|Caller ADMIN;Ticket RESOLVED|reportId = ticket;stage = REPORT;attachments = photos|Photos saved
ReportAttachmentServiceTest#otherTechnicianCannotAddPhotos|A|Ticket of another technician|reportId = ticket;stage = RESOLUTION;attachments = photos|Nothing saved|REPORT_NOT_ASSIGNED
ReportAttachmentServiceTest#technicianCannotAddPhotosToOpenReportOrUseReportStage|A|Ticket OPEN|reportId = ticket;stage = INSPECTION / REPORT;attachments = photos|Nothing saved|REPORT_NOT_IN_PROGRESS;ATTACHMENT_STAGE_INVALID
ReportAttachmentServiceTest#photoUploadedByAnotherUserIsRejected|A|Ticket IN_PROGRESS|reportId = ticket;stage = PROGRESS;attachments = photo uploaded by another user|Nothing saved|MEDIA_OWNER_MISMATCH
""")

# ============================================================== 3.21 Door Left Open Alert and Ticket
F("UC36 Automate IoT & Alerts", "Figure 3.21.3: Door Left Open: Ticket for the Locker Technician", "DoorLeftOpenAlertJob", "doorLeftOpen(boxId, {lockerId, openSince, openSeconds})",
  "Each run finds doors open longer than the admin threshold, claims the alert once and tells locker-service.",
  "Door sensors report open_since", """
DoorLeftOpenAlertJobTest#reportsDoorOpenPastThresholdOnce|N|Door open past the threshold|boxId = box;openSince = 10 min ago;openSeconds = 600 (job run twice)|claimDoorAlert once;doorLeftOpen sent once
DoorLeftOpenAlertJobTest#cutoffUsesAdminThreshold|B|Threshold 300 s|now - threshold = now - 300 s|Doors opened before now - 300 s selected
DoorLeftOpenAlertJobTest#skipsWhenDoorClosedOrAlreadyClaimed|B|Door closed / alert already sent|boxId = box|doorLeftOpen not sent
DoorLeftOpenAlertJobTest#releasesClaimWhenLockerServiceFails|A|locker-service fails|boxId = box;openSince = 10 min ago|releaseDoorAlert(boxId, now) (retried next run)
""")

F("UC36 Automate IoT & Alerts", "Figure 3.21.3: Door Left Open / Figure 3.21.4: Technician Closes the Door", "LockerService",
  "notifyDoorLeftOpen(boxId, openSeconds) / resolveReportAndClearFault(reportId, userId, request, admin)",
  "Open a DOOR_LEFT_OPEN ticket for the locker technician; the technician completes it only when the door reads closed.",
  "Box with a door sensor", """
LockerServiceDoorLeftOpenTest#occupiedBoxLeftOpenOpensATicketForTheLockerTechnicianAndTellsAdminAndCustomer|N|Box OCCUPIED;Locker technician assigned|boxId = box;openSeconds = 600|{notified, reportId}: DOOR_LEFT_OPEN ticket IN_PROGRESS;locker.door.left-open -> technician, administrators, customer
LockerServiceDoorLeftOpenTest#emptyBoxLeftOpenIsHeldForCheckAndTheTicketWaitsForAnyTechnicianWhenNoneAssigned|N|Box AVAILABLE;No technician assigned|boxId = box;openSeconds = 600|{notified, reportId}: ticket OPEN, box PENDING_CHECK
LockerServiceDoorLeftOpenTest#boxWithAnOpenTicketGetsALogLineInsteadOfASecondTicket|B|Box already has an open ticket|boxId = box;openSeconds = 900|Log line added to the open ticket, no second ticket
LockerServiceDoorLeftOpenTest#repeatedCallRightAfterTheTicketWasOpenedIsIgnored|B|Ticket opened seconds ago|boxId = box;openSeconds = 605|Ignored (DUPLICATE)
LockerServiceDoorLeftOpenTest#droneCellsAreNotReported|B|DRONE box|boxId = drone box;openSeconds = 600|skipped DRONE_CELL
LockerServiceDoorLeftOpenTest#technicianCompletesTheDoorTicketWithoutAPhotoAndTheBoxIsBackInService|N|Door reads CLOSED|reportId = door ticket;userId = assignee;request = no photo;admin = false|Ticket RESOLVED, box AVAILABLE
LockerServiceDoorLeftOpenTest#technicianCannotCompleteWhileTheSensorStillSaysTheDoorIsOpenButAdminCan|A|Door still reads OPEN|reportId = door ticket;userId = assignee / admin;admin = false / true|Admin closes the ticket|BOX_DOOR_STILL_OPEN
""")

# ============================================================== 3.22 Periodic Inspection
F("UC22 Manage Maintenance", "Figure 3.22.2: Plan an Inspection with Constraint Checks", "LockerService", "createSchedule(request)",
  "Create an inspection schedule for one locker or drone with checklist, date range and station maintenance rules.",
  "Admin or device technician signed in", """
LockerServiceInspectionTest#checklistRejectsDuplicateOrContainedCriteriaIgnoringCaseAndVietnameseAccents|A||request.checklist = items equal / contained ignoring case and accents|No schedule created|CHECKLIST_ITEM_DUPLICATE
LockerServiceInspectionTest#endDateValidationAndAutoEndAfterCompletion|A||request.endDate = before first due date;request.intervalDays = longer than the range|No schedule created|SCHEDULE_END_DATE_INVALID;SCHEDULE_INTERVAL_EXCEEDS_RANGE
LockerServiceInspectionTest#createDroneScheduleBlockedWhenAllStationDronesMaintainSameDayAndSuggestsSafeDate|B|Station with 2 drones, other drone in maintenance that day|request.droneUnitId = drone;request.startDate = same day|No schedule created, safe date suggested|STATION_ALL_DRONES_MAINTENANCE_CONFLICT
LockerServiceInspectionTest#stationWithSingleDroneIsNotRestrictedAndHasNoWarning|B|Station with a single drone|request.droneUnitId = drone;request.startDate = any day|Schedule created, no warning
LockerServiceInspectionTest#oneTimeLockerMaintenanceSchedulePutsLockerInMaintenanceAndRestoresOnPass|N|Locker ACTIVE|request.lockerId = locker;request.putInMaintenance = true (one time)|Locker MAINTENANCE, back to ACTIVE when passed
LockerServiceDroneFleetTest#technicianCreatingDroneMaintenanceSchedulePutsDroneInMaintenanceWithoutIncidentReport|N|Drone of the caller|request.droneUnitId = own drone;request.putInMaintenance = true|Drone in maintenance, no incident report
LockerServiceDroneFleetTest#technicianCannotCreateMaintenanceScheduleForOtherTechniciansDrone|A|Drone of another technician|request.droneUnitId = other technician's drone|No schedule created|DRONE_OWNERSHIP_REQUIRED
""")

F("UC31 Perform Periodic Inspection", "Figure 3.22.3: Perform an Inspection and Admin Review", "LockerService", "completeSchedule(id, req, userId, admin)",
  "The device technician submits the checklist when the cycle is due; a failed item opens a ticket; the admin reviews.",
  "Inspection schedule ACTIVE", """
LockerServiceInspectionTest#allItemsPassingAdvancesTheDueDate|N|Caller is the assigned technician|id = schedule;req.items = all PASSED;userId = technician;admin = false|200 inspection saved, waiting for review;due date advanced
LockerServiceInspectionTest#aFailingItemKeepsTheDueDateAndOpensATicketForTheInspector|N|Caller is the assigned technician|id = schedule;req.items = one FAILED;userId = technician;admin = false|Due date kept;ticket IN_PROGRESS for the inspector
LockerServiceInspectionTest#adminRecordedFailureGoesToTheSchedulesTechnicianNotTheAdmin|N|Caller ADMIN|id = schedule;req.items = one FAILED;userId = admin;admin = true|Ticket for the schedule's technician
LockerServiceInspectionTest#technicianCompletionNotifiesAdminsToRecordAndAppearsInAwaitingReviewFilter|N|Caller is the assigned technician|id = schedule;req.items = all PASSED;userId = technician;admin = false|Admins notified, schedule AWAITING_REVIEW
LockerServiceInspectionTest#droneScheduleFailureLinksPendingReportKeepsDueDateAndBlocksReinspection|N|Drone schedule|id = drone schedule;req.items = one FAILED;userId = drone technician|Drone ticket linked, due date kept, re-inspection blocked
LockerServiceInspectionTest#ktvCannotSubmitBeforeScheduleIsDue|A|Next due in 3 days|id = schedule;req.items = all PASSED;userId = technician;admin = false|Nothing saved|SCHEDULE_NOT_DUE
LockerServiceInspectionTest#onlyTheAssignedTechnicianOrAnAdminCompletes|A|Caller is another technician|id = schedule;userId = other technician;admin = false|Nothing saved|SCHEDULE_NOT_ASSIGNED
LockerServiceInspectionTest#aScheduleWaitingOnItsTicketCannotBeReinspected|A|Ticket of the last failed cycle open|id = schedule;userId = technician;admin = false|Nothing saved|SCHEDULE_PENDING_REPORT
LockerServiceInspectionTest#itemsMustMatchTheSchedulesChecklist|A||id = schedule;req.items = unknown / missing items;userId = technician|Nothing saved|CHECKLIST_ITEM_UNKNOWN
LockerServiceInspectionTest#droneTechnicianCannotReadOrCompleteLockerSchedule|A|Caller DRONE_TECHNICIAN|id = locker schedule;userId = drone technician;admin = false|Nothing saved|SCHEDULE_TARGET_FORBIDDEN
LockerServiceInspectionTest#legacyClientsStillSendAStatus|B||id = schedule;req.status = PASSED / MAYBE;userId = technician|PASSED accepted|INSPECTION_STATUS_INVALID
LockerServiceInspectionTest#adminRejectionOpensNewTicketOnRound1AndEscalatesOnRound2|B|Inspection waiting for review|id = schedule;req.reject = true, no reason / reason;userId = admin;admin = true|1st rejection: new ticket;2nd rejection: escalated|ADMIN_REJECT_REASON_REQUIRED
LockerServiceInspectionTest#failedInspectionBlocksAdminReviewUntilReportResolvedThenFlipsOverallResultToPassedWithReason|B|Failed cycle, ticket open|id = schedule;userId = admin;admin = true|Review blocked until the ticket is resolved, then PASSED with reason|SCHEDULE_PENDING_REPORT
""")

F("UC22 Manage Maintenance", "Figure 3.22.4: Assign a Substitute Technician for an Overdue Cycle", "LockerService", "assignSubstituteTechnician(id, technicianId, reason, adminId)",
  "For an overdue cycle the admin assigns a substitute technician; later cycles stay with the device technician.",
  "Inspection schedule ACTIVE", """
LockerServiceSubstitutionTest#substituteHandlesOnlyTheOverdueCycleAndPrimaryKeepsLaterCycles|N|Current cycle overdue|id = schedule;technicianId = substitute;reason = 'KTV phụ trách nghỉ';adminId = admin|SCHEDULE_SUBSTITUTE_ASSIGNED;later cycles stay with the primary (SCHEDULE_SUBSTITUTED for the primary)
LockerServiceSubstitutionTest#choosingPrimaryAgainReturnsTheCycleAndCancelsSubstitution|N|Substitute assigned|id = schedule;technicianId = primary technician;reason = null;adminId = admin|Cycle back to the primary, substitution cancelled
LockerServiceSubstitutionTest#adminCannotChangeTechnicianBeforeCycleIsOverdue|A|Next due in 2 days|id = schedule;technicianId = substitute;adminId = admin|Nothing changed|SCHEDULE_NOT_OVERDUE
LockerServiceInspectionTest#ktvSubmitThenAdminReviewRecordsBothResultsAndBlocksDeleteOrReassignWhilePending|A|Inspection waiting for review|id = schedule;technicianId = substitute;adminId = admin|Nothing changed (inspection in progress)|SCHEDULE_INSPECTION_IN_PROGRESS
""")

# ============================================================== 3.23 Locker Controller Provisioning and Cabinet Control
F("UC17 Manage Lockers & Boxes", "Figure 3.23.2: Assign a Controller to a Locker", "GatewayProvisioningService",
  "onDiscovery(mac, payload) / assign(id, request) / onSetupResult(mac, payload)",
  "Register the Pi that announces itself, assign it to a locker with the box layout and record the setup result.",
  "MQTT broker connected", """
GatewayProvisioningServiceTest#discoveryCreatesDeviceFromPiReport|N|MAC not registered yet|mac = Pi MAC;payload = discovery (firmware, ip, slots)|Controller device created
GatewayProvisioningServiceTest#discoveryWithMismatchedMacIsIgnored|A||mac = 'AA:BB:CC:DD:EE:FF';payload = discovery of another MAC|Ignored
GatewayProvisioningServiceTest#discoveryLogsControllerOnlyWithoutFabricatedDisplayRow|N|MAC not registered yet|mac = Pi MAC;payload = discovery|DISCOVERY log for the controller only
GatewayProvisioningServiceTest#assignSendsSetupMatchingContract|N|Locker without controller;Broker connected|id = device 3;request.lockerId = 5|publish iot/{mac}/command/setup (after commit): boxes with slotIndex = boxNumber - 1, status PENDING
GatewayProvisioningServiceTest#assignRejectsLockerTakenByAnotherDevice|A|Locker 5 has another controller|id = device 3;request.lockerId = 5|Not assigned|LOCKER_ALREADY_ASSIGNED
GatewayProvisioningServiceTest#assignRejectsLayoutBeyondHardware|B|Pi with 2 slots, layout with more boxes|id = device 3;request.lockerId = 5|Not assigned|LAYOUT_EXCEEDS_HARDWARE
GatewayProvisioningServiceTest#assignFailsFastWhenBrokerIsDown|A|isConnected() = false|id = device 3;request.lockerId = 5|Not assigned|MQTT_UNAVAILABLE
GatewayProvisioningServiceTest#setupResultOnlyCountsForLatestCommand|B|Setup command s-1 PENDING|mac = Pi MAC;payload = setup/result of an older / the latest command|Only the latest command sets COMPLETED
""")

F("UC36 Automate IoT & Alerts", "Figure 3.23.3: Remote Open Box from the Admin Web", "CabinetControlService", "openBox(lockerId, boxId, userId, roles)",
  "Open one box from the admin web or the technician app, log the request and the result of the cabinet.",
  "Locker with controller", """
CabinetControlServiceTest#adminStillOpensAnyBox|N|Caller ADMIN;Box holds an order|lockerId = locker;boxId = full box;userId = admin;roles = ADMIN|sendUnlockCommandAsync accepted;recordWeb(result)
CabinetControlServiceTest#technicianCannotOpenABoxHoldingAnOrder|A|Caller LOCKER_TECHNICIAN|lockerId = locker;boxId = full box / box of another locker;roles = LOCKER_TECHNICIAN|Box not opened|BOX_IN_USE;BOX_NOT_IN_LOCKER
CabinetControlServiceTest#faultyBoxStillHoldingAnOrderIsNotTestOpened|A|Box FAULT with an order inside|lockerId = locker;boxId = faulty full box;roles = LOCKER_TECHNICIAN|Box not opened|BOX_IN_USE
CabinetControlServiceTest#ticketHolderGetsOnlySafeCommandsAndLogs|A|Technician holds a ticket of the locker|lockerId = locker;boxId = box;userId = other technician;roles = LOCKER_TECHNICIAN|Only safe commands allowed|CABINET_FORBIDDEN
CabinetControlServiceTest#timeoutIsStillLoggedWhenCabinetIsOffline|A|Cabinet offline|lockerId = locker;boxId = box;roles = LOCKER_TECHNICIAN|JsonNode result TIMEOUT;recordWeb(BOX_OPEN, TIMEOUT)||Timeout logged
""")

# ============================================================== 3.24 Locker Installation and Commissioning
F("UC26 Install & Commission Locker", "Figure 3.24.2: Pair the Controller by Scanning the Kiosk QR", "CabinetCommissioningService", "bind(lockerId, rawMac, userId, roles)",
  "The technician scans the kiosk QR LOCKR-PI:<MAC>; a discovered, online and free controller is assigned with a door test.",
  "Installation record IN_PROGRESS", """
CabinetCommissioningServiceTest#qrFromTheKioskBindsTheControllerAndStartsTheSetupWithDoorTest|N|Pi announced, online and free|lockerId = new locker;rawMac = 'LOCKR-PI:<MAC>';userId = assigned technician;roles = LOCKER_TECHNICIAN|assign(id, AssignGatewayRequest(lockerId, testOpen = true))
CabinetCommissioningServiceTest#invalidMacIsRejectedBeforeLookingUpDevices|A||lockerId = new locker;rawMac = text that is not a MAC|No device lookup|CONTROLLER_MAC_INVALID
CabinetCommissioningServiceTest#controllerNeverDiscoveredCannotBeBound|A|Pi never announced|lockerId = new locker;rawMac = valid MAC|Not bound|CONTROLLER_NOT_DISCOVERED
CabinetCommissioningServiceTest#controllerOfAnotherLockerIsNotTakenOver|A|Pi assigned to another locker|lockerId = new locker;rawMac = valid MAC|Not bound|CONTROLLER_ASSIGNED_ELSEWHERE
CabinetCommissioningServiceTest#offlineControllerIsNotBound|A|Pi offline|lockerId = new locker;rawMac = valid MAC|Not bound|CONTROLLER_OFFLINE
CabinetCommissioningServiceTest#technicianOutsideTheLockerScopeCannotBind|A|Technician not in charge of the locker|lockerId = new locker;rawMac = valid MAC;userId = other technician|No device lookup|CABINET_FORBIDDEN
""")

F("UC18 Manage Locker Installation", "Figure 3.24.3: Submit and Approve the Commissioning", "LockerInstallationService", "submit(id, userId, admin) / approve(id, adminId)",
  "Submit the installation when every step and site photo is done and the cabinet data is verified; the admin approves.",
  "Installation record IN_PROGRESS", """
LockerInstallationServiceTest#completeDossierIsSubmittedThenApproved|N|Controller online, layout COMPLETED;2 site photos|id = record;userId = assigned technician;admin = false;adminId = admin|applyInstallationStatus(lockerId, COMMISSIONING), record SUBMITTED;applyInstallationStatus(lockerId, ACTIVE)
LockerInstallationServiceTest#approveAssignsTechnicianWhenLockerUnassignedAndHistoryRemainsReadable|N|Locker without technician|id = record;adminId = admin|Locker ACTIVE, installer assigned as its technician
LockerInstallationServiceTest#submitListsWhatIsMissing|A|Only 1 site photo|id = record;userId = assigned technician;admin = false|Record stays IN_PROGRESS|INSTALLATION_INCOMPLETE (list)
LockerInstallationServiceTest#submitNeedsIotDataToVerify|A|commissioning(lockerId, since) not readable|id = record;userId = assigned technician;admin = false|Record stays IN_PROGRESS|IOT_SERVICE_UNAVAILABLE
""")

# ============================================================== 3.25 Notifications and Realtime Updates
F("UC05 View Notifications", "Figure 3.25.2: Deliver a Domain Event to Users", "NotificationService", "consumeDomainEvent(event)",
  "Turn a domain event into an in-app / push notification, or relay realtime-only events to the right STOMP topic.",
  "notification.events queue", """
NotificationServiceTest#orderPaymentFailedIsNotifiedInVietnamese|N||event = payment failed of an order|create(NotificationRequest): Vietnamese text;sendToUser + sendOrderUpdate
NotificationServiceTest#orderEventWithoutMessageOnlyPushesRealtimeUpdate|B||event = order.status.changed without message|sendUserEvent only, no notification
NotificationServiceTest#silentLoyaltyChangeOnlyPushesUserEvent|B||event = loyalty.points.changed (silent)|sendUserEvent only
NotificationServiceTest#lockerAvailabilityChangeIsRelayedWithoutNotification|N||event = locker availability changed|sendToDestination(/topic/public/catalog), no notification
NotificationServiceTest#catalogChangeIsRelayedToPublicTopic|N||event = catalog.changed (promotion)|sendToDestination(/topic/public/catalog)
NotificationServiceTest#maintenanceAndDeviceChangesAreRelayedToStaffTopic|N||event = device OFFLINE / report changed|sendToDestination(/topic/staff/maintenance)
""")

# ============================================================== 3.26 AI Assistant (RAG)
F("UC06 Ask AI Assistant", "Figure 3.26.2: Ask the AI Assistant", "AssistantService", "ask(userId, roles, request)",
  "Answer from the documents the role may read, plus the asker's own orders when the question is about them.",
  "Knowledge base indexed;Model mocked", """
AssistantServiceTest#orderQuestionWithoutMatchingDocumentsStillAsksTheModelWithTheOrderData|N||userId = customer;roles = CUSTOMER;request.question = order question|load(userId, intent);answer + citations from the model with order data
AssistantServiceTest#generalQuestionNeverLoadsOrders|N||userId = customer;roles = CUSTOMER;request.question = general rule question|Orders not loaded
AssistantServiceTest#followUpToAnOrderQuestionKeepsTheOrderData|N|Previous question about orders|userId = customer;roles = CUSTOMER;request.question = follow-up|Order data kept
AssistantServiceTest#unaccentedQuestionIsRestoredForRetrievalAndTheModelButStoredAsTyped|N||userId = customer;request.question = question without diacritics|normalised question for search;stored as typed
AssistantServiceTest#unaccentedOrderQuestionIsDetectedAfterRestoration|N||userId = customer;request.question = 'don hang cua toi'|order intent detected
AssistantServiceTest#orderServiceFailureWithDocumentsAnswersFromDocumentsOnly|A|order-service down;Documents match|userId = customer;request.question = order question|Answer from documents only
AssistantServiceTest#orderServiceFailureWithoutDocumentsRefusesWithoutCallingTheModel|A|order-service down;No document|userId = customer;request.question = order question|unavailable() - polite refusal, model not called
AssistantServiceTest#restorationFailureUsesTheTypedQuestion|A|Diacritic restoration fails|userId = customer;request.question = question|Typed question used
AssistantServiceTest#orderContextSettingOffNeverLoadsOrders|B|Order context off by the admin|userId = customer;request.question = order question|Orders not loaded
AssistantServiceTest#chosenTechnicianRoleReadsTechnicianDocumentsAndNeverCustomerOrders|N|Account with LOCKER_TECHNICIAN role|userId = 7;roles = LOCKER_TECHNICIAN;request.question = question|Technician documents, no customer orders
AssistantServiceTest#roleTheAccountDoesNotHaveFallsBackToCustomer|A|Account without the chosen role|userId = 7;roles = role not held;request.question = question|Answered as CUSTOMER
AssistantServiceTest#chosenAdminRoleReadsEveryDocument|N|Account with ADMIN role|userId = 1;roles = ADMIN;request.question = question|search(vector, roles, topK) over every document
""")

# ============================================================== 3.27 Business Settings
F("UC25 Configure System", "Figure 3.27.2: Administrator Changes a Business Rule", "BusinessSettings", "update(values, adminId)",
  "Validate every key against the settings catalog, save the changed values with an audit row and refresh the cache.",
  "Admin signed in", """
BusinessSettingsTest#typedGettersNormalizeValues|N||values = {overtime-percent '12.50', require-payment-before-drop 'FALSE', rental-quick-hours list};adminId = 1|Values normalised by type
BusinessSettingsTest#auditsChangesAndResetReturnsToDefault|N||values = {send-base-fee 20000} (same value twice);adminId = 1|upsert + audit(key, old, new) once;reset returns the default
BusinessSettingsTest#itemListAcceptsOnlyAllowedItemsAndNormalizesThem|B||values = {payment methods ' sepay ,cash,,SEPAY'};adminId = 1|Saved as 'SEPAY,CASH'
BusinessSettingsTest#readsCatalogDefaultThenEnvironmentThenAdminValue|N||key = send-base-fee (default / environment / admin)|15,000 -> 18,000 -> admin value
BusinessSettingsTest#rejectsUnknownKeyWrongTypeAndDisallowedValue|A||values = {app.order.nope: 1} / wrong type / value not allowed;adminId = 1|Nothing written|SETTING_UNKNOWN
BusinessSettingsTest#rejectsInvalidBatchWithoutWritingAnything|A||values = one valid + one invalid value;adminId = 1|Nothing written (whole batch refused)|validation error
""")

# ============================================================== 3.28 Admin Dashboard and Revenue Reports
F("UC24 View Dashboard & Reports", "Figure 3.28.2: View Revenue Summary", "RevenueReportService", "summary(from, to)",
  "Sum the money actually collected in the period and compare it with the previous period.",
  "Payments and orders exist", """
RevenueReportServiceTest#summaryUsesCollectedMoneyAndLoadsPaymentsOnceWhenWindowsOverlap|N|Current and previous periods overlap|from = period start;to = period end|CollectedPayments loaded once;revenue = collected money, changes vs previous
RevenueReportServiceTest#entriesAddUpToSummaryCards|N||from = period start;to = period end|Report entries add up to the summary cards
""")

# ============================================================== 3.29 System Scheduled Jobs
F("UC35 Run Scheduled Jobs", "Figure 3.29.2: Expire Overdue Orders", "OrderService", "releaseOverdueOrders()",
  "Orders past the pickup deadline become EXPIRED and get a storage retrieval task, unless the box has an open incident.",
  "Orders past the pickup deadline", """
OrderServiceBoxIncidentTest#overdueSweepLeavesStuckOrdersInTheBox|B|SEND order STORING past the deadline;Box incident open|(scheduled run)|Order skipped (box incident open), parcel stays in the box
""")

# ============================================================== 3.30 Overdue Parcel Retrieval, Storage and Handover
F("UC28 Bring Overdue Parcel to Storage", "Figure 3.30.2: Technician Takes an Overdue Parcel to Storage / Figure 3.30.3: Transfer Request and Reassignment", "LockerService",
  "completeStorageRetrieval(...) / completeStorageDelivery(...) / requestStorageRetrievalTransfer(...) / assignStorageRetrieval(...)",
  "The locker technician takes the overdue parcel out (photo), brings it to the counter (photo) or asks for a transfer.",
  "Order EXPIRED, AWAITING_RETRIEVAL", """
LockerServiceStorageRetrievalTest#retrievalTaskIsAssignedToTheLockerTechnicianWithItsOwnDeadline|N|Locker technician assigned|createStorageRetrievalTask(order, otp, expiresAt)|Task for the locker's technician with its own deadline
LockerServiceStorageRetrievalTest#retrievalThenDeliveryEachNeedAPhoto|A|Task IN_PROGRESS|id = task;userId = technician;body = without / with photo;admin = false|storageRetrieved(orderId, notice), then storageDelivered(orderId, notice)|STORAGE_RETRIEVAL_PHOTO_REQUIRED;STORAGE_DELIVERY_PHOTO_REQUIRED
LockerServiceStorageRetrievalTest#transferRequestThenAdminGivesItToAnotherTechnicianWithANewCode|N|Task with code 111111|id = task;userId = technician;reason = 'Bận';technicianId = new technician;adminId = admin|STORAGE_TRANSFER_REQUESTED;STORAGE_RETRIEVAL_ASSIGNED: new OTP
""")

F("UC20 Monitor Orders & Journeys", "Figure 3.30.4: Confirm Storage and Hand Over at the Counter", "StorageHandoverService", "handOver(orderId, request, adminId)",
  "Hand the stored parcel to the sender or receiver after checking the phone's last 4 digits and the money still owed.",
  "Order EXPIRED, IN_STORAGE", """
StorageHandoverServiceTest#senderWithMatchingLast4IsHandedOverAndRecorded|N|Recipient SENDER|orderId = 21;request.recipient = SENDER;request.phoneLast4 = correct;adminId = 1|checkout(orderId, adminId, handover note): handed over, record saved
StorageHandoverServiceTest#receiverPhoneOnOrderIsAccepted|N|Recipient RECEIVER|orderId = 21;request.recipient = RECEIVER;request.phoneLast4 = receiver's;adminId = 1|Handed over
StorageHandoverServiceTest#collectedOutstandingIsWrittenToHistoryAndRecord|N|Fee outstanding|orderId = 21;request.outstandingCollected = true (cash);adminId = 1|Collected amount written to history and record
StorageHandoverServiceTest#wrongLast4IsRejectedBeforePhotoOrCheckout|A|Recipient RECEIVER|orderId = 21;request.phoneLast4 = wrong digits;adminId = 1|Not handed over|HANDOVER_PHONE_MISMATCH
StorageHandoverServiceTest#orderNoLongerInStorageIsRejected|A|Order COMPLETED|orderId = 21;adminId = 1|Not handed over|HANDOVER_ORDER_NOT_IN_STORAGE
StorageHandoverServiceTest#outstandingMustBeDeclaredCollected|A|Fee outstanding|orderId = 21;request.outstandingCollected = false;adminId = 1|Not handed over|HANDOVER_OUTSTANDING_NOT_COLLECTED
StorageHandoverServiceTest#unpaidOrderWithoutPaymentServiceStillCountsAsOwed|A|Order UNPAID;payment-service down|orderId = 21;request.outstandingCollected = false;adminId = 1|Not handed over|HANDOVER_OUTSTANDING_NOT_COLLECTED
StorageHandoverServiceTest#otherRecipientNeedsNamePhoneAndReason|A|Recipient OTHER|orderId = 21;request.recipient = OTHER without name / phone / reason;adminId = 1|Not handed over|HANDOVER_OTHER_RECIPIENT_INCOMPLETE
""")
