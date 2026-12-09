"""References of the Research Component Report. Numbers are given in order of first citation (IEEE).

`read` says what was consulted when the report was drafted: "full" (full text), "abstract" (abstract and bibliographic
record only, the full text is behind a paywall or a bot check) or "doc" (standard, official documentation, news).
"""

REFS = {
    "mohamed2025": ("abstract", 'A. Mohamed and M. Mohamed, "Unmanned Aerial Vehicles in Last-Mile Parcel Delivery: A State-of-the-Art Review," _Drones_, vol. 9, no. 6, Art. no. 413, Jun. 2025, doi: 10.3390/drones9060413.'),
    "zhang2025": ("full", 'Q. Zhang and E. Demir, "Parcel locker solutions for last mile delivery: a systematic literature review and future research directions," _Frontiers in Future Transportation_, vol. 6, Art. no. 1654621, 2025, doi: 10.3389/ffutr.2025.1654621.'),
    "zou2024": ("abstract", 'B. Zou, S. Wu, Y. Gong, Z. Yuan, and Y. Shi, "Delivery network design of a locker-drone delivery system," _International Journal of Production Research_, vol. 62, no. 11, pp. 4097–4121, 2024, doi: 10.1080/00207543.2023.2254402.'),
    "liu2026": ("full", 'X. Liu, H. Hu, J. Zhao, Z. Wang, and Z. He, "Locker-based Truck-Drone Routing with Integrated Considerations of Pickups, Deliveries, and No-Fly Zones," arXiv:2606.30680, 2026.'),
    "vns2026": ("doc", '"HCM City pilots drone delivery under controlled sandbox programme," _Viet Nam News_, Jan. 5, 2026. [Online]. Available: https://vietnamnews.vn/society/1743191/hcm-city-pilots-drone-delivery-under-controlled-sandbox-programme.html'),
    "mqtt5": ("doc", 'A. Banks, E. Briggs, K. Borgendale, and R. Gupta, Eds., _MQTT Version 5.0_, OASIS Standard, Mar. 7, 2019. [Online]. Available: https://docs.oasis-open.org/mqtt/mqtt/v5.0/os/mqtt-v5.0-os.html'),
    "sepay": ("doc", 'SePay, "Webhooks," developer documentation. [Online]. Available: https://docs.sepay.vn/tich-hop-webhooks.html (accessed Nov. 30, 2026).'),
    "raivi2023": ("full", 'A. M. Raivi, S. M. A. Huda, M. M. Alam, and S. Moh, "Drone Routing for Drone-Based Delivery Systems: A Review of Trajectory Planning, Charging, and Security," _Sensors_, vol. 23, no. 3, Art. no. 1463, Jan. 2023, doi: 10.3390/s23031463.'),
    "talamali2025": ("full", 'M. S. Talamali, G. Miyauchi, T. Watteyne, M. S. Couceiro, and R. Groß, "Ready, Bid, Go! On-Demand Delivery Using Fleets of Drones with Unknown, Heterogeneous Energy Storage Constraints," in _Proc. 24th Int. Conf. Autonomous Agents and Multiagent Systems (AAMAS)_, Detroit, MI, USA, May 2025, arXiv:2504.08585.'),
    "silva2025": ("abstract", 'J. Silva, R. Campos-Rebelo, N. Datia, A. Serrador, M. Pato, J. Simão, and P. Sampaio, "A Unified Communication Architecture for Smart Locker Networks and Mobile Access," in _Proc. 9th Int. Young Engineers Forum on Electrical and Computer Engineering (YEF-ECE)_, 2025, pp. 74–79, doi: 10.1109/YEF-ECE66503.2025.11117521.'),
    "seleiro2025": ("full", 'M. Seleiro, J. Simão, N. Datia, R. Rebelo, M. Pato, A. Serrador, and P. Sampaio, "A Serverless Approach for Resource-constrained Smart Locker Networks," _Procedia Computer Science_, vol. 256, pp. 602–609, 2025, doi: 10.1016/j.procs.2025.02.157.'),
    "beniwal2022": ("abstract", 'G. Beniwal and A. Singhrova, "A systematic literature review on IoT gateways," _Journal of King Saud University – Computer and Information Sciences_, vol. 34, no. 10, pp. 9541–9563, Nov. 2022, doi: 10.1016/j.jksuci.2021.11.007.'),
    "puthiyidam2024": ("full", 'J. J. Puthiyidam and S. Joseph, "Internet of Things Network Performance: Impact of Message and Client sizes and Reliability Levels," _ECTI Transactions on Electrical Engineering, Electronics, and Communications_, vol. 22, no. 1, Feb. 2024, doi: 10.37936/ecti-eec.2024221.252941.'),
    "lee2013": ("abstract", 'S. Lee, H. Kim, D. Hong, and H. Ju, "Correlation analysis of MQTT loss and delay according to QoS level," in _Proc. Int. Conf. Information Networking (ICOIN)_, 2013, pp. 714–717, doi: 10.1109/ICOIN.2013.6496715.'),
    "juluri2023": ("abstract", 'K. Juluri and S. Nune, "Semantic Idempotency for Exactly-Once Business Effects in At-Least-Once Distributed Messaging Systems," _The Eastasouth Journal of Information System and Computer Science_, vol. 1, no. 1, pp. 207–218, Aug. 2023, doi: 10.58812/esiscs.v1i01.1223.'),
    "desai2026": ("full", 'J. B. Desai, "Reliable Event-Driven Processing in Distributed Systems: Stage-Aware Retries, Idempotency, and Exactly-Once Semantics," _Journal of Information Systems Engineering and Management_, vol. 11, no. 2s, pp. 1449–1461, Feb. 2026, doi: 10.52783/jisem.v11i2s.14608.'),
    "mavlink": ("doc", 'MAVLink, "Protocol Overview," MAVLink Developer Guide. [Online]. Available: https://mavlink.io/en/about/overview.html (accessed Nov. 30, 2026).'),
    "rfc8032": ("doc", 'S. Josefsson and I. Liusvaara, "Edwards-Curve Digital Signature Algorithm (EdDSA)," IETF RFC 8032, Jan. 2017. [Online]. Available: https://www.rfc-editor.org/rfc/rfc8032'),
    "rfc6455": ("doc", 'I. Fette and A. Melnikov, "The WebSocket Protocol," IETF RFC 6455, Dec. 2011. [Online]. Available: https://www.rfc-editor.org/rfc/rfc6455'),
}


class Cite:
    def __init__(self):
        self.order = []

    def __call__(self, *keys):
        out = []
        for k in keys:
            if k not in REFS:
                raise KeyError(k)
            if k not in self.order:
                self.order.append(k)
            out.append(f"[{self.order.index(k) + 1}]")
        return ", ".join(out)

    def mark(self, key):
        """Citation for the literature matrix: a dagger marks works read as abstract only."""
        return self(key) + ("†" if REFS[key][0] == "abstract" else "")

    def listing(self):
        return [(i + 1, k, REFS[k][1]) for i, k in enumerate(self.order)]
