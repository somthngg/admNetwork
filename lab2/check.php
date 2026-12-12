<?php
require '/var/www/html/lib/base.php';
$logger = \OC::$server->get(\Psr\Log\LoggerInterface::class);
$checks = [
    'Nextcloud установлен' => \OC::$server->getConfig()->getSystemValue('installed', false),
    'Режим обслуживания выключен' => !\OC::$server->getConfig()->getSystemValue('maintenance', false),
    'Каталог данных доступен для записи' => is_writable('/var/www/html/data'),
    'Файл статуса доступен для чтения' => is_readable('/var/www/html/status.php'),
    'Имя nextcloud в списке доверенных доменов' => in_array('nextcloud', \OC::$server->getConfig()->getSystemValue('trusted_domains', []))
];
foreach ($checks as $name => $ok) {
    $msg = ($ok ? 'OK' : 'FAIL').' — '.$name;
    $logger->info($msg, ['app'=>'lab-check']);
    echo $msg.PHP_EOL;
}
