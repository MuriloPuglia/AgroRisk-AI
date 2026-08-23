import logging


def configurar_logger():
    """
    Configura o logger padrão da aplicação.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    return logging.getLogger("AgroRisk")
    
logger = configurar_logger()
